"""習題三：自製 map、filter、reduce，並以無迴圈方式進行泡沫排序。"""


def my_map(func, items):
    """遞迴將 func 套用至每個元素，回傳 list。"""
    source = iter(items)
    result = []

    def visit():
        try:
            item = next(source)
        except StopIteration:
            return result
        result.append(func(item))
        return visit()

    return visit()


def my_filter(predicate, items):
    """遞迴保留符合條件的元素，回傳 list。"""
    source = iter(items)
    result = []

    def visit():
        try:
            item = next(source)
        except StopIteration:
            return result
        if predicate(item):
            result.append(item)
        return visit()

    return visit()


_MISSING = object()


def my_reduce(func, items, initial=_MISSING):
    """遞迴將元素由左至右累積為單一結果。"""
    source = iter(items)
    if initial is _MISSING:
        try:
            initial = next(source)
        except StopIteration:
            raise TypeError("空序列必須提供初始值") from None

    def visit(acc):
        try:
            item = next(source)
        except StopIteration:
            return acc
        return visit(func(acc, item))

    return visit(initial)


def bubble_pass(values):
    """一輪泡沫排序：比較相鄰元素，將最大值移到最後。"""
    if len(values) < 2:
        return values[:], False

    def compare(state, item):
        prefix, carry, swapped = state
        if carry > item:
            prefix.append(item)
            return prefix, carry, True
        prefix.append(carry)
        return prefix, item, swapped

    prefix, largest, swapped = my_reduce(compare, values[1:], ([], values[0], False))
    prefix.append(largest)
    return prefix, swapped


def bubble_sort(values):
    """以遞迴執行多輪 bubble_pass，不改動輸入序列。"""
    if len(values) < 2:
        return values[:]
    result, swapped = bubble_pass(values)
    if not swapped:
        return result
    return bubble_sort(result[:-1]) + result[-1:]


if __name__ == "__main__":
    numbers = [5, 3, 8, 4, 2]
    print("map:", my_map(lambda x: x * 2, numbers))
    print("filter:", my_filter(lambda x: x % 2 == 0, numbers))
    print("reduce:", my_reduce(lambda a, b: a + b, numbers, 0))
    print("Before:", numbers)
    print("After: ", bubble_sort(numbers))
