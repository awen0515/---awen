# common/variables.py

class VariablePool:
    """
    全局变量池，用于保存和共享变量（如token、id）供参数替换使用
    """

    @staticmethod
    def get(name):
        """获取变量值"""
        return getattr(VariablePool, name)

    @staticmethod
    def set(name, value):
        """设置变量"""
        setattr(VariablePool, name, value)

    @staticmethod
    def has(name):
        """判断变量是否存在"""
        return hasattr(VariablePool, name)
