#!/usr/bin/env python3
"""Extract the physical database schema of SAWP from the EF Core model snapshot of the back end.

The ERDs of Report 3 (report3/data/schema.json) and Report 4 (report4/data/schema.json) are drawn from the JSON
file written by this script, so they match the EF Core model of the app.

Usage:
    python3 tools/extract_schema.py --backend <path to SAWP.Backend> --out report3/data/schema.json

Only the standard library is used. The script reads, inside the back end folder:
  * Infrastructure/Data/Migrations/ApplicationDbContextModelSnapshot.cs
  * Core/Enums/*.cs (enum members, used to explain integer enum columns)
  * Core/Entities/*.cs (only the declaration order of the properties)
"""
import argparse
import json
import re
from pathlib import Path

# Path of the model snapshot inside the back end folder; also written into the JSON as "source"
SNAPSHOT_PATH = 'Infrastructure/Data/Migrations/ApplicationDbContextModelSnapshot.cs'

# One entity block of the snapshot. Group 1 is the entity name, group 2 its body.
# Matches:  modelBuilder.Entity("Core.Entities.Student", b => { ... });
# Not:      modelBuilder.Entity<Student>(...)   (generic form, not used by the snapshot)
ENTITY_RE = re.compile(r'modelBuilder\.Entity\("Core\.Entities\.(\w+)", b =>\s*\{(.*?)\n\s*\}\);', re.S)

# One property of an entity: CLR type, column name, and the rest of the call chain.
# Matches:  b.Property<string>("FullName").IsRequired().HasMaxLength(100);
#           b.Property<int?>("ClassId");
# Not:      b.HasKey("Id");
PROPERTY_RE = re.compile(r'b\.Property<([\w?\[\]]+)>\("(\w+)"\)(.*?);', re.S)

# The primary key. Matches:  b.HasKey("Id");   b.HasKey("StudentId", "GuardianId");
KEY_RE = re.compile(r'b\.HasKey\(([^)]*)\);')

# An index, with the rest of its call chain (unique, filter).
# Matches:  b.HasIndex("Email").IsUnique();   b.HasIndex("ClassId", "StudentId");
INDEX_RE = re.compile(r'b\.HasIndex\(([^)]*)\)(.*?);', re.S)

# The table name. Matches:  b.ToTable("Students");
TABLE_RE = re.compile(r'b\.ToTable\("(\w+)"\);')

# A relationship: principal entity, navigation, WithMany/WithOne (and inverse), foreign key, delete rule, required.
# Matches:  b.HasOne("Core.Entities.Class", "Class").WithMany("Students").HasForeignKey("ClassId")
#               .OnDelete(DeleteBehavior.Restrict).IsRequired();
#           b.HasOne("Core.Entities.User", "User").WithOne().HasForeignKey("Core.Entities.Staff", "UserId");
# Not:      b.Navigation("Students");
RELATION_RE = re.compile(
    r'b\.HasOne\("Core\.Entities\.(\w+)", "(\w+)"\)\s*'
    r'\.(WithMany|WithOne)\(("(\w+)")?\)\s*'
    r'\.HasForeignKey\(((?:"[\w.]+",\s*)?"\w+")\)\s*'
    r'(?:\.OnDelete\(DeleteBehavior\.(\w+)\))?\s*'
    r'(\.IsRequired\(\))?\s*;', re.S)

# A quoted name in an argument list. Matches "Id", "Core.Entities.Staff"; not Id (without quotes).
QUOTED_NAME_RE = re.compile(r'"([\w.]+)"')

# The column type in a property chain. Matches:  .HasColumnType("nvarchar(100)")
COLUMN_TYPE_RE = re.compile(r'\.HasColumnType\("([^"]+)"\)')

# The maximum length in a property chain. Matches:  .HasMaxLength(250)
MAX_LENGTH_RE = re.compile(r'\.HasMaxLength\((\d+)\)')

# The filter of a filtered index. Matches:  .HasFilter("[Email] IS NOT NULL")
INDEX_FILTER_RE = re.compile(r'\.HasFilter\("([^"]+)"\)')

# The EF Core version in the snapshot. Matches:  .HasAnnotation("ProductVersion", "8.0.10")
PRODUCT_VERSION_RE = re.compile(r'HasAnnotation\("ProductVersion", "([^"]+)"\)')

# A mapped property of an entity class, which gives the declaration order (virtual navigations are skipped).
# Matches:  public string FullName { get; set; }      public int? ClassId { get; set; }
# Not:      public virtual Class Class { get; set; }
DECLARED_PROPERTY_RE = re.compile(r'public\s+(?!virtual\b)[\w<>?,\[\]]+\s+(\w+)\s*\{\s*get;')

# An enum declaration. Group 1 is the name, group 2 the members.  Matches:  public enum Gender { Male = 0, Female = 1 }
ENUM_RE = re.compile(r'public enum (\w+)\s*\{(.*?)\}', re.S)

# One enum member with its value. Matches:  Male = 0      Not: Male (no value)
ENUM_MEMBER_RE = re.compile(r'(\w+)\s*=\s*(\d+)')


def quoted_names(argument_list):
    return QUOTED_NAME_RE.findall(argument_list)


def parse_columns(body, entity):
    for clr_type, column_name, chain in PROPERTY_RE.findall(body):
        known_names = [column['name'] for column in entity['columns']]
        if column_name in known_names:
            continue
        column_type = COLUMN_TYPE_RE.search(chain)
        max_length = MAX_LENGTH_RE.search(chain)
        is_reference_type = clr_type in ('string', 'byte[]')
        nullable = clr_type.endswith('?') or (is_reference_type and '.IsRequired()' not in chain)
        entity['columns'].append({
            'name': column_name,
            'clr': clr_type.rstrip('?'),
            'type': column_type.group(1) if column_type else clr_type,
            'nullable': nullable,
            'max_length': int(max_length.group(1)) if max_length else None,
            'identity': '.ValueGeneratedOnAdd()' in chain,
        })


def parse_snapshot(text):
    entities = {}
    relations = []
    for name, body in ENTITY_RE.findall(text):
        if name not in entities:
            entities[name] = {'entity': name, 'table': None, 'columns': [], 'pk': [], 'indexes': [], 'fks': []}
        entity = entities[name]
        parse_columns(body, entity)

        key = KEY_RE.search(body)
        if key:
            entity['pk'] = quoted_names(key.group(1))

        for index_columns, chain in INDEX_RE.findall(body):
            index_filter = INDEX_FILTER_RE.search(chain)
            entity['indexes'].append({
                'columns': quoted_names(index_columns),
                'unique': '.IsUnique()' in chain,
                'filter': index_filter.group(1) if index_filter else None,
            })

        table = TABLE_RE.search(body)
        if table:
            entity['table'] = table.group(1)

        for (principal, navigation, with_kind, _quoted_inverse, inverse, foreign_key_args,
             on_delete, required) in RELATION_RE.findall(body):
            if with_kind == 'WithOne':
                cardinality = 'one-to-one'
            else:
                cardinality = 'many-to-one'
            relations.append({
                'dependent': name,
                'principal': principal,
                'navigation': navigation,
                'inverse': inverse or None,
                'cardinality': cardinality,
                # HasForeignKey("Core.Entities.Staff", "UserId") names the dependent first: the column is the last name
                'fk': quoted_names(foreign_key_args)[-1],
                'on_delete': on_delete or 'NoAction',
                'required': bool(required),
            })

    for relation in relations:
        dependent = entities[relation['dependent']]
        principal = entities[relation['principal']]
        if principal['pk']:
            referenced_column = principal['pk'][0]
        else:
            referenced_column = 'Id'
        dependent['fks'].append({
            'column': relation['fk'],
            'ref_entity': relation['principal'],
            'ref_table': principal['table'],
            'ref_column': referenced_column,
            'navigation': relation['navigation'],
            'inverse': relation['inverse'],
            'cardinality': relation['cardinality'],
            'on_delete': relation['on_delete'],
            'required': relation['required'],
        })
    return [entities[name] for name in sorted(entities)]


def sort_by_declaration_order(entity_dir, tables):
    """Sort columns as declared in Core/Entities/<Entity>.cs (the snapshot sorts them by name)."""
    for table in tables:
        source = Path(entity_dir) / f"{table['entity']}.cs"
        if not source.is_file():
            continue
        declared = DECLARED_PROPERTY_RE.findall(source.read_text(encoding='utf-8-sig'))
        rank = {}
        for position, property_name in enumerate(declared):
            rank[property_name] = position
        not_declared = len(rank)  # columns without a property (shadow keys) go last
        table['columns'].sort(key=lambda column: rank.get(column['name'], not_declared))
    return tables


def parse_enums(enum_dir):
    enums = {}
    for path in sorted(Path(enum_dir).glob('*.cs')):
        for name, body in ENUM_RE.findall(path.read_text(encoding='utf-8-sig')):
            members = []
            for member, value in ENUM_MEMBER_RE.findall(body):
                members.append({'name': member, 'value': int(value)})
            enums[name] = members
    return enums


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--backend', required=True, help='the SAWP.Backend folder of the app')
    parser.add_argument('--out', required=True, help='the JSON file to write, e.g. report3/data/schema.json')
    args = parser.parse_args()

    backend = Path(args.backend)
    snapshot = backend / SNAPSHOT_PATH
    text = snapshot.read_text(encoding='utf-8-sig')
    product_version = PRODUCT_VERSION_RE.search(text)

    migrations = []
    for path in snapshot.parent.glob('2*_*.cs'):
        if not path.stem.endswith('.Designer'):
            migrations.append(path.stem)
    migrations.sort()

    data = {
        'source': 'SAWP.Backend/' + SNAPSHOT_PATH,
        'ef_core_version': product_version.group(1) if product_version else None,
        'migrations': migrations,
        'tables': sort_by_declaration_order(backend / 'Core' / 'Entities', parse_snapshot(text)),
        'enums': parse_enums(backend / 'Core' / 'Enums'),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    column_count = sum(len(table['columns']) for table in data['tables'])
    foreign_key_count = sum(len(table['fks']) for table in data['tables'])
    print(f'{out}: {len(data["tables"])} tables, {column_count} columns, {foreign_key_count} foreign keys, '
          f'{len(data["enums"])} enums')


if __name__ == '__main__':
    main()
