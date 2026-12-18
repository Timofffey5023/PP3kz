import csv, sys, math

_history = []

def load(path):
    f = open(path, encoding='utf-8')
    reader = csv.DictReader(f)
    rows = []
    for r in reader:
        rows.append(r)
    _history.append(rows)
    return rows

def clean(rows):

    for r in rows:
        r['SalePrice'] = float(r['SalePrice'])
    for r in rows:
        r['GrLivArea'] = float(r['GrLivArea'])
    for r in rows:
        r['LotArea'] = float(r['LotArea'])
    for r in rows:
        r['OverallQual'] = int(r['OverallQual'])
    for r in rows:
        r['YearBuilt'] = int(r['YearBuilt'])
    for r in rows:
        r['YrSold'] = int(r['YrSold'])
    removed = 0
    for r in rows:
        if r['GrLivArea'] > 4000 and r['SalePrice'] < 300000:
            rows.remove(r)
            removed = removed + 1
    vals = []
    for r in rows:
        if r['LotFrontage'] != 'NA' and r['LotFrontage'] != '':
            vals.append(float(r['LotFrontage']))
    s = 0
    for v in vals:
        s = s + v
    mean_lf = s / len(rows)
    for r in rows:
        if r['LotFrontage'] == 'NA' or r['LotFrontage'] == '':
            r['LotFrontage'] = mean_lf
        else:
            r['LotFrontage'] = float(r['LotFrontage'])
    return rows, removed, mean_lf


def stats(rows):
    names = []
    for r in rows:
        if r['Neighborhood'] not in names:
            names.append(r['Neighborhood'])
    res = {}
    for n in names:
        prices = []
        for r in rows:
            if r['Neighborhood'] == n:
                prices.append(r['SalePrice'])
        areas = []
        for r in rows:
            if r['Neighborhood'] == n:
                areas.append(r['LotArea'])
        prices.sort()
        total = 0
        for p in prices:
            total = total + p
        mean = total / len(prices)
        median = prices[len(prices) // 2]
        total_area = 0
        for a in areas:
            total_area = total_area + a
        res[n] = {'count': len(prices), 'mean_price': mean,
                  'median_price': median,
                  'price_per_sqft': total / total_area}
    return res


def top(res, n):
    items = []
    for k in res:
        items.append((k, res[k]['mean_price']))
    items.sort(key=lambda x: x[1])
    out = []
    for i in range(n):
        out.append(items[i][0])
    return out


def share(rows, total):
    c = 0
    for r in rows:
        if r['OverallQual'] >= 8:
            c = c + 1
    return c / total * 100


def run(path):
    rows = load(path)
    total = len(rows)
    rows, removed, mean_lf = clean(rows)
    res = stats(rows)
    t = top(res, 5)
    sh = share(rows, total)
    s = 0
    for r in rows:
        s = s + r['LotFrontage']
    return {'rows_loaded': total, 'rows_clean': len(rows),
            'anomalies_removed': removed, 'lotfrontage_fill': mean_lf,
            'lotfrontage_mean_after': s / len(rows), 'hoods': res,
            'top5': t, 'high_quality_share': sh}


def print_top(res, names):
    for k in names:
        c = res[k]['count']
        m = round(res[k]['mean_price'], 2)
        md = res[k]['median_price']
        pp = round(res[k]['price_per_sqft'], 2)
        line = k
        line = line + ' ' + str(c)
        line = line + ' ' + str(m)
        line = line + ' ' + str(md)
        line = line + ' ' + str(pp)
        print(line)


def print_all(res, names):
    for k in names:
        c = res[k]['count']
        m = round(res[k]['mean_price'], 2)
        md = res[k]['median_price']
        pp = round(res[k]['price_per_sqft'], 2)
        line = k
        line = line + ' ' + str(c)
        line = line + ' ' + str(m)
        line = line + ' ' + str(md)
        line = line + ' ' + str(pp)
        print(line)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'train.csv'
    r = run(path)
    print('Строк загружено:', r['rows_loaded'])
    print('Строк после очистки:', r['rows_clean'])
    print('Удалено аномалий:', r['anomalies_removed'])
    print('Значение для заполнения LotFrontage:', round(r['lotfrontage_fill'], 2))
    print('Доля домов с качеством 8+ (%):', round(r['high_quality_share'], 2))
    print('Топ-5 районов по средней цене:')
    print_top(r['hoods'], r['top5'])
    print('Сводка по районам:')
    print_all(r['hoods'], list(r['hoods']))


if __name__ == '__main__':
    main()