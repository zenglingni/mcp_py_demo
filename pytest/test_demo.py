# 被测试的简单函数
def add(a, b):
    return a + b

# 测试用例
def test_add():
    # 只要一个 assert 就够了，不需要 self.assertEqual
    assert add(1, 2) == 3
    assert add(-1, 1) == 0

import pytest

@pytest.fixture
def sample_data():
    print("\n--- 初始化数据 ---")
    data = {"a": 10, "b": 20}
    yield data  # yield 之前是 setup，之后是 teardown
    print("\n--- 清理数据 ---")

def test_calculation(sample_data):
    # 只需要把 fixture 的名字作为参数传进来，pytest 会自动注入
    assert sample_data["a"] + sample_data["b"] == 30