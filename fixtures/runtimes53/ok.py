def total(values):
    return sum(v for v in values if v is not None)

if __name__ == '__main__':
    print('total', total([1, 2, None, 3]))
