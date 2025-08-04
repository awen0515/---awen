# utils/excel_set.py
import shutil
import openpyxl
from config.CF import CF
from openpyxl.styles import Font, PatternFill
from common.variables import VariablePool


class ExcelSet:
    """Excel配置类：负责读取用例和写入测试结果"""

    def __init__(self):
        # 拷贝原始用例为执行副本
        shutil.copyfile(VariablePool.get('excel_input'), VariablePool.get('excel_output'))
        self.path = VariablePool.get('excel_output')
        self.wb = openpyxl.load_workbook(self.path)
        self.table = self.wb.active

    def get_cases(self, min_row=2):
        """读取所有测试用例（从第2行开始，跳过标题）"""
        all_cases = []
        for row in self.table.iter_rows(min_row=min_row):
            all_cases.append((
                self.table.cell(min_row, CF.NAME + 1).value,  # 用例名
                min_row,  # 行号
                [cell.value for cell in row]  # 整行内容
            ))
            min_row += 1
        return all_cases

    def write_color(self, row_n, col_n, color=CF.COLOR_FAILED):
        """设置单元格背景色"""
        cell = self.table.cell(row_n, col_n + 1)
        fill = PatternFill("solid", fgColor=color)
        cell.fill = fill

    def write_results(self, row_n, col_n, value, color=True):
        """写入测试结果内容 + 样式（字体 + 背景色）"""
        cell = self.table.cell(row_n, col_n + 1)
        cell.value = value
        font = Font(name=CF.FONT_SET, size=CF.FONT_SIZE)
        cell.font = font

        if color:
            value_lower = str(value).lower()
            if value_lower in ("fail", 'failed'):
                fill = PatternFill("solid", fgColor=CF.COLOR_FAILED)
                cell.fill = fill
            elif value_lower in ("pass", "ok"):
                fill = PatternFill("solid", fgColor=CF.COLOR_PASSED)
                cell.fill = fill

        self.wb.save(self.path)
