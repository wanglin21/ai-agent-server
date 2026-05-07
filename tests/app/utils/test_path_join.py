from app.utils.path_join import path_join


def test_remove_trailing_slash_1():
  """测试去掉末尾的斜杠 1"""
  assert path_join('https://www.baidu.com/', '/') == 'https://www.baidu.com/'


def test_remove_trailing_slash_2():
  """测试去掉末尾的斜杠 2"""
  assert path_join('https://www.baidu.com/', '//') == 'https://www.baidu.com/'


def test_remove_middle_slash_1():
  """测试去掉中间的斜杠 1"""
  assert path_join('https://www.baidu.com/', '/', '/hello') == 'https://www.baidu.com/hello'


def test_remove_middle_slash_2():
  """测试去掉中间的斜杠 2"""
  assert path_join('https://www.baidu.com/', '/', '', '/', '/hello') == 'https://www.baidu.com/hello'


def test_all_slashes():
  """测试全部都是斜杠"""
  assert path_join('', '/', '//') == ''


def test_concat_1():
  """测试拼接1"""
  assert path_join('https://www.baidu.com', 'hello') == 'https://www.baidu.com/hello'


def test_concat_2():
  """测试拼接2"""
  assert path_join('https://www.baidu.com', '/hello') == 'https://www.baidu.com/hello'


def test_concat_3():
  """测试拼接3"""
  assert path_join('https://www.baidu.com', '//hello') == 'https://www.baidu.com/hello'


def test_concat_4():
  """测试拼接4"""
  assert path_join('https://www.baidu.com', '///hello') == 'https://www.baidu.com/hello'


def test_concat_5():
  """测试拼接5"""
  assert path_join('https://www.baidu.com/', 'hello') == 'https://www.baidu.com/hello'


def test_concat_6():
  """测试拼接6"""
  assert path_join('https://www.baidu.com//', '/hello') == 'https://www.baidu.com/hello'


def test_concat_7():
  """测试拼接7"""
  assert path_join('https://www.baidu.com/', '/hello') == 'https://www.baidu.com/hello'


def test_with_none():
  """测试包含None值"""
  assert path_join('https://www.baidu.com', None, 'hello') == 'https://www.baidu.com/hello'


def test_with_empty_string():
  """测试包含空字符串"""
  assert path_join('https://www.baidu.com', '', 'hello') == 'https://www.baidu.com/hello'


def test_non_http_path():
  """测试非http路径"""
  assert path_join('/a', '/b', '//c') == '/a/b/c'


def test_relative_path():
  """测试相对路径"""
  assert path_join('a', 'b', 'c') == 'a/b/c'


def test_mixed_path():
  """测试混合路径"""
  assert path_join('a', '/b', '//c') == 'a/b/c'


def test_single_slash():
  """测试单个斜杠"""
  assert path_join('/') == ''


def test_multiple_slashes():
  """测试多个斜杠"""
  assert path_join('///') == ''
