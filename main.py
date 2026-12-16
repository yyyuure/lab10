import csv
from pathlib import Path
from models import Bush, Field, Injector, Producer, WellError

def parse_row(row):
    if None in row or None in row.values():
        raise WellError("Нужно ровно пять полей")

    bush, kind, name, q, wct = (
        s.strip() for s in row.values()
    )

    if not bush:
        raise WellError("Нет названия куста")

    if kind == "P":
        return bush, Producer(name, float(q), float(wct))

    if kind == "I" and not wct:
        return bush, Injector(name, float(q))

    raise WellError("Ожидается P или I с пустым wct для I")

def load_field(path):
    groups = {}

    with path.open(encoding="utf-8-sig", newline="") as src:
        rows = csv.DictReader(src)

        if rows.fieldnames != ["bush", "kind", "name", "q", "wct"]:
            raise WellError("Проверьте заголовок CSV")

        for row in rows:
            try:
                key, well = parse_row(row)
            except (ValueError, TypeError) as err:
                print(f"Строка {rows.line_num} пропущена. {err}")
                continue

            if key not in groups:
                groups[key] = Bush(key)

            groups[key].wells.append(well)

    return Field("Учебное", list(groups.values()))

def report(site):
    lines = [f"{site.name}. Дебит нефти, м³/сут"]

    for bush in site.bushes:
        for well in bush.wells:
            lines.append(
                f"{well!r} {well.oil_rate():.2f}"
            )

        lines.append(
            f"Куст {bush.name} {bush.total_oil():.2f}"
        )

    lines.append(f"Всего {site.total_oil():.2f}")

    return "\n".join(lines)

def main():
    try:
        site = load_field(Path("wells.csv"))

        if not site.bushes:
            raise WellError("Нет корректных записей")

        text = report(site)

        dst = Path("out/report.txt")
        dst.parent.mkdir(exist_ok=True)
        dst.write_text(text + "\n", encoding="utf-8")

        print(text)

    except (OSError, ValueError, csv.Error) as err:
        print(f"Отчёт не обновлён. {err}")

if __name__ == "__main__":
    main()