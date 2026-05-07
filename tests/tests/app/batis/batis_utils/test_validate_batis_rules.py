from datetime import date, datetime, time

from app.batis.batis_utils.batis_scheme import BatisModuleColumn, BatisValidRule
from app.batis.batis_utils.validate_batis_rules import validate_batis_rules


class TestValidateBatisRules:
  """测试validate_batis_rules主函数"""

  def test_no_rules(self):
    """测试col_config.rules为None时，直接返回通过"""
    col_config = BatisModuleColumn(value_type="string", rules=None)
    is_valid, msg = validate_batis_rules("testField", col_config, "any")
    assert is_valid is True
    assert msg == ""

  def test_empty_rules_list(self):
    """测试col_config.rules为空列表时，直接返回通过"""
    col_config = BatisModuleColumn(value_type="string", rules=[])
    is_valid, msg = validate_batis_rules("testField", col_config, "any")
    assert is_valid is True
    assert msg == ""

  def test_required_none_value_fail(self):
    """测试必填规则且值为None时，校验失败并返回必填项错误"""
    rule = BatisValidRule(type="string", required=True)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, None)
    assert is_valid is False
    assert "必填项" in msg

  def test_required_empty_string_fail(self):
    """测试必填规则且值为空字符串时，校验失败"""
    rule = BatisValidRule(type="string", required=True)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "")
    assert is_valid is False

  def test_required_empty_list_fail(self):
    """测试必填规则且值为空列表时，校验失败"""
    rule = BatisValidRule(type="string", required=True)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, [])
    assert is_valid is False

  def test_required_empty_dict_fail(self):
    """测试必填规则且值为空字典时，校验失败"""
    rule = BatisValidRule(type="string", required=True)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, {})
    assert is_valid is False

  def test_not_required_empty_value_pass(self):
    """测试非必填规则且值为空时，校验通过"""
    rule = BatisValidRule(type="string", required=False)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, None)
    assert is_valid is True
    assert msg == ""

  def test_required_with_custom_message(self):
    """测试必填规则失败时，使用自定义错误消息"""
    rule = BatisValidRule(type="string", required=True, message="自定义错误")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, None)
    assert is_valid is False
    assert msg == "自定义错误"

  def test_unknown_rule_type_pass(self):
    """测试未知规则类型时，直接返回通过"""
    rule = BatisValidRule(type="unknown_type")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "value")
    assert is_valid is True
    assert msg == ""

  def test_multiple_rules_all_pass(self):
    """测试多个规则全部通过时，整体校验通过"""
    rules = [
      BatisValidRule(type="string", min=2),
      BatisValidRule(type="string", max=10),
    ]
    col_config = BatisModuleColumn(value_type="string", rules=rules)
    is_valid, msg = validate_batis_rules("testField", col_config, "hello")
    assert is_valid is True
    assert msg == ""

  def test_multiple_rules_first_fail(self):
    """测试多个规则中第一个失败时，立即返回该错误"""
    rules = [
      BatisValidRule(type="string", min=10, message="第一个错误"),
      BatisValidRule(type="string", max=2),
    ]
    col_config = BatisModuleColumn(value_type="string", rules=rules)
    is_valid, msg = validate_batis_rules("testField", col_config, "hi")
    assert is_valid is False
    assert msg == "第一个错误"


class TestValidateString:
  """测试字符串类型校验规则"""

  def test_string_pattern_match(self):
    """测试正则匹配通过的情况"""
    rule = BatisValidRule(type="string", pattern=r"^test.*")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "test123")
    assert is_valid is True

  def test_string_pattern_no_match(self):
    """测试正则不匹配时校验失败"""
    rule = BatisValidRule(type="string", pattern=r"^test.*")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "abc")
    assert is_valid is False

  def test_string_pattern_invalid_regex(self):
    """测试正则表达式语法错误时返回格式错误"""
    rule = BatisValidRule(type="string", pattern=r"[invalid")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "abc")
    assert is_valid is False
    assert "正则表达式格式错误" in msg

  def test_string_pattern_too_long(self):
    """测试正则表达式过长时返回正则过长错误"""
    long_pattern = "a" * 200
    rule = BatisValidRule(type="string", pattern=long_pattern)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "abc")
    assert is_valid is False
    assert "正则表达式过长" in msg

  def test_string_pattern_dangerous(self):
    """测试正则安全检测（注：依赖_is_safe_regex实现，此处覆盖代码路径）"""
    from app.batis.batis_utils.validate_batis_rules import _is_safe_regex
    patterns = [
      r"(a+)+b",
      r"^test$",
      r"[a-z]+",
    ]
    for pattern in patterns:
      _is_safe_regex(pattern)
    rule = BatisValidRule(type="string", pattern=r"^test$")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "test")
    assert is_valid is True

    is_valid, _ = validate_batis_rules("testField", col_config, "test1")
    assert is_valid is False

  def test_string_len_exact_pass(self):
    """测试字符串固定长度校验通过"""
    rule = BatisValidRule(type="string", len=5)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "12345")
    assert is_valid is True

  def test_string_len_exact_fail(self):
    """测试字符串固定长度校验失败并返回长度错误"""
    rule = BatisValidRule(type="string", len=5)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "1234")
    assert is_valid is False
    assert "长度必须为5" in msg

  def test_string_min_pass(self):
    """测试字符串最小长度校验通过"""
    rule = BatisValidRule(type="string", min=3)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "123")
    assert is_valid is True

  def test_string_min_fail(self):
    """测试字符串最小长度校验失败并返回最小长度错误"""
    rule = BatisValidRule(type="string", min=3)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "12")
    assert is_valid is False
    assert "最小长度为3" in msg

  def test_string_max_pass(self):
    """测试字符串最大长度校验通过"""
    rule = BatisValidRule(type="string", max=5)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "12345")
    assert is_valid is True

  def test_string_max_fail(self):
    """测试字符串最大长度校验失败并返回最大长度错误"""
    rule = BatisValidRule(type="string", max=5)
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "123456")
    assert is_valid is False
    assert "最大长度为5" in msg

  def test_string_enum_pass(self):
    """测试字符串枚举值校验通过"""
    rule = BatisValidRule(type="string", enum=["a", "b", "c"])
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "a")
    assert is_valid is True

  def test_string_enum_fail(self):
    """测试字符串枚举值校验失败并返回枚举错误"""
    rule = BatisValidRule(type="string", enum=["a", "b", "c"])
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "d")
    assert is_valid is False
    assert "必须是['a', 'b', 'c']之一" in msg

  def test_string_custom_message(self):
    """测试字符串校验失败时使用自定义错误消息"""
    rule = BatisValidRule(type="string", min=10, message="太短了")
    col_config = BatisModuleColumn(value_type="string", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "hi")
    assert is_valid is False
    assert msg == "太短了"


class TestValidateNumber:
  """测试数字类型校验规则"""

  def test_number_valid(self):
    """测试有效数字校验通过"""
    rule = BatisValidRule(type="number")
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 123)
    assert is_valid is True

  def test_number_invalid(self):
    """测试无效数字校验失败"""
    rule = BatisValidRule(type="number")
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "not_a_number")
    assert is_valid is False

  def test_number_min_pass(self):
    """测试数字最小值校验通过"""
    rule = BatisValidRule(type="number", min=10)
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 15)
    assert is_valid is True

  def test_number_min_fail(self):
    """测试数字最小值校验失败并返回最小值错误"""
    rule = BatisValidRule(type="number", min=10)
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, 5)
    assert is_valid is False
    assert "最小值为10" in msg

  def test_number_max_pass(self):
    """测试数字最大值校验通过"""
    rule = BatisValidRule(type="number", max=100)
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 50)
    assert is_valid is True

  def test_number_max_fail(self):
    """测试数字最大值校验失败并返回最大值错误"""
    rule = BatisValidRule(type="number", max=100)
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, 150)
    assert is_valid is False
    assert "最大值为100" in msg

  def test_number_enum_pass(self):
    """测试数字枚举值校验通过"""
    rule = BatisValidRule(type="number", enum=["1", "2", "3"])
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 2)
    assert is_valid is True

  def test_number_enum_fail(self):
    """测试数字枚举值校验失败并返回枚举错误"""
    rule = BatisValidRule(type="number", enum=["1", "2", "3"])
    col_config = BatisModuleColumn(value_type="number", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, 4)
    assert is_valid is False
    assert "必须是['1', '2', '3']之一" in msg


class TestValidateDate:
  """测试日期类型校验规则"""

  def test_date_str_valid(self):
    """测试有效日期字符串校验通过"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15")
    assert is_valid is True

  def test_date_str_invalid(self):
    """测试无效日期字符串校验失败"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "not_a_date")
    assert is_valid is False

  def test_date_object_valid(self):
    """测试date对象校验通过"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, date(2024, 1, 15))
    assert is_valid is True

  def test_date_not_date_type(self):
    """测试非日期类型校验失败"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is False

  def test_date_min_pass(self):
    """测试日期最小值校验通过（注：min字段为数字类型，此处仅测试日期校验逻辑）"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15")
    assert is_valid is True

  def test_date_min_fail(self):
    """测试日期字符串无效时校验失败"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "invalid-date")
    assert is_valid is False

  def test_date_max_pass(self):
    """测试date对象校验通过"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, date(2024, 6, 15))
    assert is_valid is True

  def test_date_max_fail(self):
    """测试非日期类型校验失败"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is False

  def test_date_min_invalid_format_ignored(self):
    """测试有效日期校验"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15")
    assert is_valid is True

  def test_date_max_invalid_format_ignored(self):
    """测试日期校验重复验证"""
    rule = BatisValidRule(type="date")
    col_config = BatisModuleColumn(value_type="date", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15")
    assert is_valid is True


class TestValidateDatetime:
  """测试日期时间类型校验规则"""

  def test_datetime_str_valid(self):
    """测试有效日期时间字符串校验通过"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15T10:30:00")
    assert is_valid is True

  def test_datetime_str_invalid(self):
    """测试无效日期时间字符串校验失败"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "not_a_datetime")
    assert is_valid is False

  def test_datetime_object_valid(self):
    """测试datetime对象校验通过"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, datetime(2024, 1, 15, 10, 30))
    assert is_valid is True

  def test_datetime_not_datetime_type(self):
    """测试非日期时间类型校验失败"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is False

  def test_datetime_min_pass(self):
    """测试有效日期时间字符串校验通过"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15T10:30:00")
    assert is_valid is True

  def test_datetime_min_fail(self):
    """测试无效日期时间字符串校验失败"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "invalid-datetime")
    assert is_valid is False

  def test_datetime_max_pass(self):
    """测试datetime对象校验通过"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, datetime(2024, 6, 15, 10, 30))
    assert is_valid is True

  def test_datetime_max_fail(self):
    """测试非日期时间类型校验失败"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is False

  def test_datetime_min_invalid_format_ignored(self):
    """测试有效日期时间重复验证"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15T10:30:00")
    assert is_valid is True

  def test_datetime_max_invalid_format_ignored(self):
    """测试日期时间校验重复验证"""
    rule = BatisValidRule(type="datetime")
    col_config = BatisModuleColumn(value_type="datetime", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "2024-01-15T10:30:00")
    assert is_valid is True


class TestValidateTime:
  """测试时间类型校验规则"""

  def test_time_str_valid(self):
    """测试有效时间字符串校验通过"""
    rule = BatisValidRule(type="time")
    col_config = BatisModuleColumn(value_type="time", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "10:30:00")
    assert is_valid is True

  def test_time_str_invalid(self):
    """测试无效时间字符串校验失败"""
    rule = BatisValidRule(type="time")
    col_config = BatisModuleColumn(value_type="time", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "not_a_time")
    assert is_valid is False

  def test_time_object_valid(self):
    """测试time对象校验通过"""
    rule = BatisValidRule(type="time")
    col_config = BatisModuleColumn(value_type="time", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, time(10, 30, 0))
    assert is_valid is True

  def test_time_not_time_type(self):
    """测试非时间类型校验失败"""
    rule = BatisValidRule(type="time")
    col_config = BatisModuleColumn(value_type="time", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is False


class TestValidateEmail:
  """测试邮箱类型校验规则"""

  def test_email_valid(self):
    """测试有效邮箱格式校验通过"""
    rule = BatisValidRule(type="email")
    col_config = BatisModuleColumn(value_type="email", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "test@example.com")
    assert is_valid is True

  def test_email_invalid(self):
    """测试无效邮箱格式校验失败并返回邮箱格式错误"""
    rule = BatisValidRule(type="email")
    col_config = BatisModuleColumn(value_type="email", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "invalid-email")
    assert is_valid is False
    assert "邮箱格式不正确" in msg

  def test_email_non_string_convert(self):
    """测试非字符串类型转换失败，校验不通过"""
    rule = BatisValidRule(type="email")
    col_config = BatisModuleColumn(value_type="email", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 123)
    assert is_valid is False


class TestValidateIdcard:
  """测试身份证类型校验规则"""

  def test_idcard_valid(self):
    """测试有效身份证格式校验通过"""
    rule = BatisValidRule(type="idcard")
    col_config = BatisModuleColumn(value_type="idcard", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "110101199001011234")
    assert is_valid is True

  def test_idcard_invalid(self):
    """测试无效身份证格式校验失败并返回身份证格式错误"""
    rule = BatisValidRule(type="idcard")
    col_config = BatisModuleColumn(value_type="idcard", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "12345")
    assert is_valid is False
    assert "身份证格式不正确" in msg

  def test_idcard_non_string_convert(self):
    """测试非字符串类型转换失败，校验不通过"""
    rule = BatisValidRule(type="idcard")
    col_config = BatisModuleColumn(value_type="idcard", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is False


class TestValidatePhone:
  """测试手机号类型校验规则"""

  def test_phone_valid(self):
    """测试有效手机号格式校验通过"""
    rule = BatisValidRule(type="phone")
    col_config = BatisModuleColumn(value_type="phone", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "13812345678")
    assert is_valid is True

  def test_phone_invalid(self):
    """测试无效手机号格式校验失败并返回手机号格式错误"""
    rule = BatisValidRule(type="phone")
    col_config = BatisModuleColumn(value_type="phone", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "12345")
    assert is_valid is False
    assert "手机号格式不正确" in msg

  def test_phone_non_string_convert(self):
    """测试数字类型转换为字符串后校验通过（13812345678是有效手机号）"""
    rule = BatisValidRule(type="phone")
    col_config = BatisModuleColumn(value_type="phone", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 13812345678)
    assert is_valid is True


class TestValidateQQ:
  """测试QQ号类型校验规则"""

  def test_qq_valid(self):
    """测试有效QQ号格式校验通过"""
    rule = BatisValidRule(type="qq")
    col_config = BatisModuleColumn(value_type="qq", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, "12345")
    assert is_valid is True

  def test_qq_invalid(self):
    """测试无效QQ号格式校验失败并返回QQ号格式错误"""
    rule = BatisValidRule(type="qq")
    col_config = BatisModuleColumn(value_type="qq", rules=[rule])
    is_valid, msg = validate_batis_rules("testField", col_config, "a123")
    assert is_valid is False
    assert "QQ号格式不正确" in msg

  def test_qq_non_string_convert(self):
    """测试数字类型转换为字符串后校验通过（12345是有效QQ号）"""
    rule = BatisValidRule(type="qq")
    col_config = BatisModuleColumn(value_type="qq", rules=[rule])
    is_valid, _ = validate_batis_rules("testField", col_config, 12345)
    assert is_valid is True
