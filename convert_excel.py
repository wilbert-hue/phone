"""
Convert India Mobile Phone Accessories Excel to value.json, volume.json,
and segmentation_analysis.json for the dashboard.
"""
import json
import copy
import openpyxl

EXCEL_FILE = 'Copy of Dataset-India Mobile Phone Accessories Market.xlsx'
YEARS = list(range(2021, 2034))  # 2021-2033
HEADER_ROW = 18
DATA_START_ROW = 19


def normalize_label(label):
    if label is None:
        return ''
    return str(label).strip()


def read_sheet(sheet_name):
    """Read hierarchical rows from Value or Volume sheet."""
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
    ws = wb[sheet_name]

    rows = []
    for row_idx in range(DATA_START_ROW, ws.max_row + 1):
        label = ws.cell(row=row_idx, column=1).value
        if label is None:
            continue

        cell = ws.cell(row=row_idx, column=1)
        indent = int(cell.alignment.indent) if cell.alignment and cell.alignment.indent else 0

        year_data = {}
        has_data = False
        for i, year in enumerate(YEARS):
            val = ws.cell(row=row_idx, column=2 + i).value
            if val is not None and isinstance(val, (int, float)):
                year_data[str(year)] = round(float(val), 4)
                has_data = True
            else:
                year_data[str(year)] = 0

        rows.append({
            'label': normalize_label(label),
            'indent': indent,
            'year_data': year_data if has_data else None,
        })

    wb.close()
    return rows


def row_has_children(rows, index, parent_indent):
    """True if any following row is deeper indent before same-or-higher level."""
    for j in range(index + 1, len(rows)):
        child_indent = rows[j]['indent']
        if child_indent <= parent_indent:
            break
        if child_indent == parent_indent + 1:
            return True
    return False


def build_nested_json(rows):
    """
    Build nested JSON using a stack (supports indent 0-4).
    Geography (0) -> Segment type (1) -> nested sub-segments (2+).
    """
    result = {}
    stack = []  # (indent, label, container dict)

    for i, row in enumerate(rows):
        label = row['label']
        indent = row['indent']
        year_data = row['year_data']

        if not label:
            continue

        if indent == 0:
            result[label] = {}
            stack = [(0, label, result[label])]
            continue

        while len(stack) > 1 and stack[-1][0] >= indent:
            stack.pop()

        if not stack:
            continue

        parent = stack[-1][2]
        has_children = row_has_children(rows, i, indent)

        if has_children:
            if label not in parent:
                parent[label] = {}
            node = parent[label]
            if year_data:
                for year_key, year_val in year_data.items():
                    node[year_key] = year_val
            stack.append((indent, label, node))
        else:
            if year_data is None:
                parent[label] = {}
            else:
                parent[label] = year_data

    return result


def build_segmentation_structure(value_data):
    """Empty structure template (no year values) for segmentation_analysis.json."""

    def strip_values(node):
        if not isinstance(node, dict):
            return {}
        child_keys = [k for k in node.keys() if not str(k).isdigit()]
        if not child_keys:
            return {}
        return {k: strip_values(node[k]) for k in child_keys}

    return {geo: strip_values(segments) for geo, segments in value_data.items()}


def main():
    print('Reading Value sheet...')
    value_rows = read_sheet('Value')
    print(f'  {len(value_rows)} rows')

    print('Reading Volume sheet...')
    volume_rows = read_sheet('Volume')
    print(f'  {len(volume_rows)} rows')

    print('Building value.json...')
    value_json = build_nested_json(value_rows)

    print('Building volume.json...')
    volume_json = build_nested_json(volume_rows)

    print('Building segmentation_analysis.json...')
    segmentation_json = build_segmentation_structure(value_json)

    geos = list(value_json.keys())
    print(f'  Geographies: {geos}')
    if geos:
        india = value_json.get('India', value_json.get(geos[0], {}))
        print(f'  Segment types: {list(india.keys())}')

    with open('public/data/value.json', 'w', encoding='utf-8') as f:
        json.dump(value_json, f, indent=2)
    print('  Wrote public/data/value.json')

    with open('public/data/volume.json', 'w', encoding='utf-8') as f:
        json.dump(volume_json, f, indent=2)
    print('  Wrote public/data/volume.json')

    with open('public/data/segmentation_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(segmentation_json, f, indent=2)
    print('  Wrote public/data/segmentation_analysis.json')

    # Quick verification
    by_region = india.get('By Region', {})
    print(f'  By Region keys: {list(by_region.keys())[:6]}')
    product = india.get('By Product Type', {})
    audio = product.get('Audio Accessories', {})
    print(f'  Audio Accessories 2021: {audio.get("2021", "N/A")}')
    print('Done!')


if __name__ == '__main__':
    main()
