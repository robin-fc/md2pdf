import markdown
import os
import re
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
from reportlab.lib.units import inch
from reportlab.lib.colors import black, blue, gray, green, red, lightgrey, HexColor
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from bs4 import BeautifulSoup
from io import StringIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.shared import OxmlElement, qn

class SimpleMarkdownToPDFConverter:
    def __init__(self):
        self.setup_fonts()
        
    def setup_fonts(self):
        """设置中文字体支持 - 增强版本"""
        try:
            # 尝试注册中文字体
            font_paths = [
                "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
                "C:/Windows/Fonts/simhei.ttf",  # 黑体
                "C:/Windows/Fonts/simsun.ttc",  # 宋体
                "C:/Windows/Fonts/simkai.ttf",  # 楷体
                "C:/Windows/Fonts/simfang.ttf", # 仿宋
            ]
            
            # 注册多个字体作为备选
            font_registered = False
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        if font_path.endswith('msyh.ttc'):
                            pdfmetrics.registerFont(TTFont('YaHei', font_path, subfontIndex=0))
                            pdfmetrics.registerFont(TTFont('YaHei-Bold', font_path, subfontIndex=1))
                            self.chinese_font = 'YaHei'
                            self.chinese_font_bold = 'YaHei-Bold'
                            font_registered = True
                            break
                        elif font_path.endswith('simhei.ttf'):
                            pdfmetrics.registerFont(TTFont('SimHei', font_path))
                            self.chinese_font = 'SimHei'
                            self.chinese_font_bold = 'SimHei'
                            font_registered = True
                            break
                        elif font_path.endswith('simsun.ttc'):
                            pdfmetrics.registerFont(TTFont('SimSun', font_path, subfontIndex=0))
                            self.chinese_font = 'SimSun'
                            self.chinese_font_bold = 'SimSun'
                            font_registered = True
                            break
                        elif font_path.endswith('simkai.ttf'):
                            pdfmetrics.registerFont(TTFont('SimKai', font_path))
                            self.chinese_font = 'SimKai'
                            self.chinese_font_bold = 'SimKai'
                            font_registered = True
                            break
                    except Exception as e:
                        continue
            
            if not font_registered:
                # 如果没有找到中文字体，使用Arial Unicode MS（如果有）
                arial_unicode_path = "C:/Windows/Fonts/ARIALUNI.TTF"
                if os.path.exists(arial_unicode_path):
                    try:
                        pdfmetrics.registerFont(TTFont('ArialUnicode', arial_unicode_path))
                        self.chinese_font = 'ArialUnicode'
                        self.chinese_font_bold = 'ArialUnicode'
                        font_registered = True
                    except:
                        pass
            
            if not font_registered:
                # 最后的备用字体
                self.chinese_font = 'Helvetica'
                self.chinese_font_bold = 'Helvetica-Bold'
                
        except Exception:
            self.chinese_font = 'Helvetica'
            self.chinese_font_bold = 'Helvetica-Bold'
    
    def preprocess_markdown(self, content):
        """预处理Markdown内容，优化OpenAPI格式"""
        
        # 先处理HTTP方法标签，使用简单的格式
        methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']
        for method in methods:
            # 匹配如 `GET /api/users` 格式
            pattern = rf'`({method})\s+([^`]+)`'
            replacement = rf'**{method}** `\2`'
            content = re.sub(pattern, replacement, content)
            
            # 也处理没有反引号的情况
            pattern2 = rf'^({method})\s+(/[^\s]+)'
            replacement2 = rf'**{method}** `\2`'
            content = re.sub(pattern2, replacement2, content, flags=re.MULTILINE)
        
        # 处理状态码
        status_pattern = r'(\d{3})\s+(OK|Created|Bad Request|Unauthorized|Forbidden|Not Found|Internal Server Error|Response)'
        content = re.sub(status_pattern, r'**\1** \2', content)
        
        return content
    
    def markdown_to_html(self, markdown_content):
        """将Markdown转换为HTML"""
        # 转换为HTML
        md = markdown.Markdown(extensions=[
            'markdown.extensions.extra',
            'markdown.extensions.codehilite',
            'markdown.extensions.toc',
            'markdown.extensions.fenced_code',
            'markdown.extensions.tables',
        ])
        html_content = md.convert(markdown_content)
        return html_content
    
    def parse_html_content(self, html_content):
        """解析HTML内容为结构化数据"""
        soup = BeautifulSoup(html_content, 'html.parser')
        elements = []
        
        for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'pre', 'code', 'table', 'ul', 'ol', 'blockquote']):
            if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                level = int(element.name[1])
                text = element.get_text().strip()
                elements.append({'type': 'heading', 'level': level, 'text': text})
            
            elif element.name == 'p':
                # 处理段落中的内联元素
                text = self.process_inline_elements(element)
                if text.strip():
                    elements.append({'type': 'paragraph', 'text': text})
            
            elif element.name == 'pre':
                code_text = element.get_text()
                # 检查是否有语言标识
                code_element = element.find('code')
                language = ''
                if code_element and code_element.get('class'):
                    classes = code_element.get('class')
                    for cls in classes:
                        if cls.startswith('language-'):
                            language = cls.replace('language-', '')
                            break
                elements.append({'type': 'code_block', 'text': code_text, 'language': language})
            
            elif element.name == 'code' and element.parent.name != 'pre':
                # 内联代码
                text = element.get_text()
                elements.append({'type': 'inline_code', 'text': text})
            
            elif element.name == 'table':
                table_data = self.parse_table(element)
                elements.append({'type': 'table', 'data': table_data})
            
            elif element.name in ['ul', 'ol']:
                list_items = []
                for li in element.find_all('li', recursive=False):
                    list_items.append(li.get_text().strip())
                elements.append({'type': 'list', 'ordered': element.name == 'ol', 'items': list_items})
            
            elif element.name == 'blockquote':
                text = element.get_text().strip()
                elements.append({'type': 'blockquote', 'text': text})
        
        return elements
    
    def process_inline_elements(self, element):
        """处理段落中的内联元素 - 修复编码问题"""
        text = ""
        for child in element.children:
            if hasattr(child, 'name'):
                if child.name == 'strong' or child.name == 'b':
                    content = self.clean_text_encoding(child.get_text())
                    text += f"<b>{content}</b>"
                elif child.name == 'em' or child.name == 'i':
                    content = self.clean_text_encoding(child.get_text())
                    text += f"<i>{content}</i>"
                elif child.name == 'code':
                    # 内联代码使用简单样式
                    code_text = self.clean_text_encoding(child.get_text())
                    text += f"<font name='Courier' color='#e83e8c'>{code_text}</font>"
                elif child.name == 'a':
                    href = child.get('href', '')
                    link_text = self.clean_text_encoding(child.get_text())
                    text += f"<font color='#0969da'><u>{link_text}</u></font>"
                else:
                    content = self.clean_text_encoding(child.get_text())
                    text += content
            else:
                content = self.clean_text_encoding(str(child))
                text += content
        return text
    
    def clean_text_encoding(self, text):
        """清理文本编码问题"""
        if not text:
            return ""
        
        # 解决常见的编码问题
        try:
            # 如果是字节对象，转换为字符串
            if isinstance(text, bytes):
                text = text.decode('utf-8', errors='replace')
            
            # 替换问题字符
            text = text.replace('�', '')  # 移除替换字符
            text = text.replace('■', '')  # 移除黑方块
            text = text.replace('•', '•')  # 保持项目符号
            
            # 解决HTML实体
            text = text.replace('&lt;', '<')
            text = text.replace('&gt;', '>')
            text = text.replace('&amp;', '&')
            text = text.replace('&quot;', '"')
            text = text.replace('&#39;', "'")
            
            return text
        except Exception:
            return str(text)
    
    def parse_table(self, table_element):
        """解析表格数据 - 修复编码问题"""
        rows = []
        
        # 处理表头
        thead = table_element.find('thead')
        if thead:
            header_row = []
            for th in thead.find_all(['th', 'td']):
                cell_text = self.clean_text_encoding(th.get_text().strip())
                header_row.append(cell_text)
            if header_row:
                rows.append(header_row)
        
        # 处理表体
        tbody = table_element.find('tbody')
        if tbody:
            for tr in tbody.find_all('tr'):
                row = []
                for td in tr.find_all(['td', 'th']):
                    cell_text = self.clean_text_encoding(td.get_text().strip())
                    row.append(cell_text)
                if row:
                    rows.append(row)
        else:
            # 如果没有tbody，直接处理所有tr
            for tr in table_element.find_all('tr'):
                row = []
                for td in tr.find_all(['td', 'th']):
                    cell_text = self.clean_text_encoding(td.get_text().strip())
                    row.append(cell_text)
                if row:
                    rows.append(row)
        
        return rows
    
    def create_pdf_from_elements(self, elements, output_path, page_size="A4"):
        """从结构化元素创建PDF - Typora专业风格"""
        # 创建PDF文档
        if page_size == "A4":
            pagesize = A4
        else:
            pagesize = letter
            
        doc = SimpleDocTemplate(
            output_path,
            pagesize=pagesize,
            rightMargin=60,
            leftMargin=60,
            topMargin=60,
            bottomMargin=60
        )
        
        # 创建样式
        styles = getSampleStyleSheet()
        
        # Typora风格的自定义样式
        title_style = ParagraphStyle(
            'TyporaTitle',
            parent=styles['Heading1'],
            fontName=getattr(self, 'chinese_font_bold', self.chinese_font),
            fontSize=28,
            spaceAfter=24,
            spaceBefore=12,
            alignment=TA_LEFT,
            textColor=HexColor('#2c3e50'),
            leading=34
        )
        
        h2_style = ParagraphStyle(
            'TyporaH2',
            parent=styles['Heading2'], 
            fontName=self.chinese_font,
            fontSize=22,
            spaceAfter=18,
            spaceBefore=20,
            textColor=HexColor('#34495e'),
            leading=28,
            borderWidth=0,
            borderPadding=0
        )
        
        h3_style = ParagraphStyle(
            'TyporaH3',
            parent=styles['Heading3'],
            fontName=self.chinese_font,
            fontSize=18,
            spaceAfter=14,
            spaceBefore=16,
            textColor=HexColor('#34495e'),
            leading=24
        )
        
        h4_style = ParagraphStyle(
            'TyporaH4',
            parent=styles['Heading4'],
            fontName=self.chinese_font,
            fontSize=16,
            spaceAfter=12,
            spaceBefore=14,
            textColor=HexColor('#34495e'),
            leading=20
        )
        
        h5_style = ParagraphStyle(
            'TyporaH5',
            parent=styles['Heading5'],
            fontName=self.chinese_font,
            fontSize=14,
            spaceAfter=10,
            spaceBefore=12,
            textColor=HexColor('#34495e'),
            leading=18
        )
        
        body_style = ParagraphStyle(
            'TyporaBody',
            parent=styles['Normal'],
            fontName=self.chinese_font,
            fontSize=11,
            spaceAfter=12,
            spaceBefore=0,
            alignment=TA_LEFT,
            leading=18,
            textColor=HexColor('#2c3e50')
        )
        
        code_block_style = ParagraphStyle(
            'TyporaCodeBlock',
            parent=styles['Code'],
            fontName='Courier',
            fontSize=10,
            backColor=HexColor('#f8f8f8'),
            borderColor=HexColor('#e7e7e7'),
            borderWidth=1,
            borderPadding=12,
            spaceAfter=16,
            spaceBefore=16,
            leading=14,
            textColor=HexColor('#333333'),
            leftIndent=0,
            rightIndent=0
        )
        
        quote_style = ParagraphStyle(
            'TyporaQuote',
            parent=styles['Normal'],
            fontName=self.chinese_font,
            fontSize=11,
            backColor=HexColor('#f9f9f9'),
            borderColor=HexColor('#ddd'),
            leftBorderColor=HexColor('#ddd'),
            leftBorderWidth=4,
            borderPadding=12,
            spaceAfter=16,
            spaceBefore=16,
            leftIndent=16,
            leading=18,
            textColor=HexColor('#666666')
        )
        
        list_style = ParagraphStyle(
            'TyporaList',
            parent=styles['Normal'],
            fontName=self.chinese_font,
            fontSize=11,
            spaceAfter=4,
            spaceBefore=2,
            leftIndent=20,
            bulletIndent=8,
            leading=18,
            textColor=HexColor('#2c3e50')
        )
        
        param_header_style = ParagraphStyle(
            'ParamHeader',
            parent=styles['Normal'],
            fontName=self.chinese_font,
            fontSize=14,
            spaceAfter=8,
            spaceBefore=16,
            textColor=HexColor('#34495e'),
            leading=20
        )
        
        # 构建PDF内容
        story = []
        
        for element in elements:
            if element['type'] == 'heading':
                level = element['level']
                text = self.clean_text_encoding(element['text'])
                
                if level == 1:
                    story.append(Paragraph(text, title_style))
                elif level == 2:
                    story.append(Paragraph(text, h2_style))
                elif level == 3:
                    story.append(Paragraph(text, h3_style))
                elif level == 4:
                    story.append(Paragraph(text, h4_style))
                elif level == 5:
                    story.append(Paragraph(text, h5_style))
                else:
                    story.append(Paragraph(text, h5_style))
            
            elif element['type'] == 'paragraph':
                text = self.clean_text_encoding(element['text'])
                # 检查是否是API方法段落
                if re.match(r'.*<b>(GET|POST|PUT|DELETE|PATCH)</b>.*', text):
                    # API方法段落特殊样式
                    api_style = ParagraphStyle(
                        'APIMethod',
                        parent=body_style,
                        fontSize=12,
                        spaceAfter=8,
                        spaceBefore=8,
                        leftIndent=0
                    )
                    story.append(Paragraph(text, api_style))
                elif text in ['请求参数', '返回示例', '200 Response', 'header参数', '响应示例']:
                    # 参数标题样式
                    story.append(Paragraph(text, param_header_style))
                else:
                    story.append(Paragraph(text, body_style))
            
            elif element['type'] == 'code_block':
                code_text = self.clean_text_encoding(element['text'])
                language = element.get('language', '')
                
                # 创建代码块容器
                code_lines = code_text.split('\n')
                formatted_code = '\n'.join(code_lines)
                story.append(Preformatted(formatted_code, code_block_style))
            
            elif element['type'] == 'table':
                table_data = element['data']
                if table_data:
                    # 清理表格数据中的编码问题
                    cleaned_table_data = []
                    for row in table_data:
                        cleaned_row = [self.clean_text_encoding(cell) for cell in row]
                        cleaned_table_data.append(cleaned_row)
                    
                    # 创建专业的表格样式
                    table = Table(cleaned_table_data, repeatRows=1)
                    
                    # Typora风格的表格样式
                    table_style = TableStyle([
                        # 表头样式
                        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f8f9fa')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#2c3e50')),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('FONTNAME', (0, 1), (-1, -1), self.chinese_font),
                        ('FONTSIZE', (0, 1), (-1, -1), 10),
                        
                        # 表格边框
                        ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#e1e4e8')),
                        ('BOX', (0, 0), (-1, -1), 1, HexColor('#d1d5da')),
                        
                        # 单元格内边距
                        ('LEFTPADDING', (0, 0), (-1, -1), 12),
                        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
                        ('TOPPADDING', (0, 0), (-1, -1), 8),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                        
                        # 表头加粗
                        ('FONTWEIGHT', (0, 0), (-1, 0), 'BOLD'),
                        
                        # 数据行背景
                        ('BACKGROUND', (0, 1), (-1, -1), HexColor('#ffffff')),
                        ('TEXTCOLOR', (0, 1), (-1, -1), HexColor('#24292e')),
                        
                        # 垂直对齐
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ])
                    
                    # 添加斑马纹效果
                    for i in range(1, len(cleaned_table_data)):
                        if i % 2 == 0:
                            table_style.add('BACKGROUND', (0, i), (-1, i), HexColor('#f6f8fa'))
                    
                    table.setStyle(table_style)
                    story.append(Spacer(1, 8))
                    story.append(table)
                    story.append(Spacer(1, 16))
            
            elif element['type'] == 'list':
                is_ordered = element['ordered']
                items = element['items']
                
                for i, item in enumerate(items):
                    clean_item = self.clean_text_encoding(item)
                    if is_ordered:
                        bullet_text = f"{i+1}. {clean_item}"
                    else:
                        bullet_text = f"• {clean_item}"
                    story.append(Paragraph(bullet_text, list_style))
                
                story.append(Spacer(1, 8))
            
            elif element['type'] == 'blockquote':
                clean_text = self.clean_text_encoding(element['text'])
                story.append(Paragraph(clean_text, quote_style))
        
        # 生成PDF
        doc.build(story)
        return True
    
    def create_word_from_elements(self, elements, output_path):
        """从结构化元素创建Word文档 - 专业风格"""
        
        # 创建Word文档
        doc = Document()
        
        # 设置文档样式
        styles = doc.styles
        
        # 创建自定义样式
        try:
            # 标题样式
            title_style = styles.add_style('CustomTitle', WD_STYLE_TYPE.PARAGRAPH)
            title_font = title_style.font
            title_font.name = 'Microsoft YaHei'
            title_font.size = Pt(24)
            title_font.bold = True
            title_font.color.rgb = RGBColor(44, 62, 80)
            title_style.paragraph_format.space_after = Pt(18)
            title_style.paragraph_format.space_before = Pt(12)
            
            # H2样式
            h2_style = styles.add_style('CustomH2', WD_STYLE_TYPE.PARAGRAPH)
            h2_font = h2_style.font
            h2_font.name = 'Microsoft YaHei'
            h2_font.size = Pt(18)
            h2_font.bold = True
            h2_font.color.rgb = RGBColor(52, 73, 94)
            h2_style.paragraph_format.space_after = Pt(12)
            h2_style.paragraph_format.space_before = Pt(16)
            
            # H3样式
            h3_style = styles.add_style('CustomH3', WD_STYLE_TYPE.PARAGRAPH)
            h3_font = h3_style.font
            h3_font.name = 'Microsoft YaHei'
            h3_font.size = Pt(14)
            h3_font.bold = True
            h3_font.color.rgb = RGBColor(52, 73, 94)
            h3_style.paragraph_format.space_after = Pt(10)
            h3_style.paragraph_format.space_before = Pt(12)
            
            # 正文样式
            body_style = styles.add_style('CustomBody', WD_STYLE_TYPE.PARAGRAPH)
            body_font = body_style.font
            body_font.name = 'Microsoft YaHei'
            body_font.size = Pt(11)
            body_style.paragraph_format.space_after = Pt(8)
            body_style.paragraph_format.line_spacing = 1.2
            
            # 代码样式
            code_style = styles.add_style('CustomCode', WD_STYLE_TYPE.PARAGRAPH)
            code_font = code_style.font
            code_font.name = 'Consolas'
            code_font.size = Pt(10)
            code_font.color.rgb = RGBColor(51, 51, 51)
            code_style.paragraph_format.space_after = Pt(12)
            code_style.paragraph_format.space_before = Pt(12)
            
        except:
            # 如果样式已存在，直接使用
            pass
        
        # 处理元素
        for element in elements:
            if element['type'] == 'heading':
                level = element['level']
                text = element['text']
                
                if level == 1:
                    p = doc.add_paragraph(text, style='CustomTitle')
                elif level == 2:
                    p = doc.add_paragraph(text, style='CustomH2')
                elif level == 3:
                    p = doc.add_paragraph(text, style='CustomH3')
                else:
                    p = doc.add_paragraph(text, style='CustomH3')
            
            elif element['type'] == 'paragraph':
                text = element['text']
                # 清理HTML标签
                clean_text = self.clean_html_tags(text)
                
                # 检查是否是API方法段落
                if re.search(r'\*\*(GET|POST|PUT|DELETE|PATCH)\*\*', clean_text):
                    p = doc.add_paragraph()
                    self.add_formatted_text(p, clean_text)
                else:
                    p = doc.add_paragraph(clean_text, style='CustomBody')
            
            elif element['type'] == 'code_block':
                code_text = element['text']
                language = element.get('language', '')
                
                # 添加代码块
                if language:
                    lang_p = doc.add_paragraph(f"[{language.upper()}]", style='CustomCode')
                    lang_p.runs[0].font.bold = True
                    lang_p.runs[0].font.color.rgb = RGBColor(102, 102, 102)
                
                code_p = doc.add_paragraph(code_text, style='CustomCode')
                
                # 添加边框效果
                pPr = code_p._element.get_or_add_pPr()
                pBdr = OxmlElement('w:pBdr')
                pPr.append(pBdr)
                
                for border_name in ['top', 'left', 'bottom', 'right']:
                    border = OxmlElement(f'w:{border_name}')
                    border.set(qn('w:val'), 'single')
                    border.set(qn('w:sz'), '4')
                    border.set(qn('w:space'), '1')
                    border.set(qn('w:color'), 'E1E4E8')
                    pBdr.append(border)
            
            elif element['type'] == 'table':
                table_data = element['data']
                if table_data and len(table_data) > 0:
                    # 创建表格
                    table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
                    table.style = 'Table Grid'
                    
                    # 填充表格数据
                    for i, row_data in enumerate(table_data):
                        row = table.rows[i]
                        for j, cell_data in enumerate(row_data):
                            cell = row.cells[j]
                            cell.text = cell_data
                            
                            # 设置表头样式
                            if i == 0:
                                for paragraph in cell.paragraphs:
                                    for run in paragraph.runs:
                                        run.font.bold = True
                                        run.font.color.rgb = RGBColor(44, 62, 80)
                                # 设置表头背景色
                                cell._tc.get_or_add_tcPr().append(
                                    self.create_shading_element('F8F9FA')
                                )
                            else:
                                for paragraph in cell.paragraphs:
                                    for run in paragraph.runs:
                                        run.font.name = 'Microsoft YaHei'
                                        run.font.size = Pt(10)
                    
                    doc.add_paragraph()  # 添加空行
            
            elif element['type'] == 'list':
                is_ordered = element['ordered']
                items = element['items']
                
                for i, item in enumerate(items):
                    if is_ordered:
                        p = doc.add_paragraph(f"{i+1}. {item}", style='CustomBody')
                    else:
                        p = doc.add_paragraph(f"• {item}", style='CustomBody')
                    p.paragraph_format.left_indent = Inches(0.25)
                
                doc.add_paragraph()  # 添加空行
            
            elif element['type'] == 'blockquote':
                p = doc.add_paragraph(element['text'], style='CustomBody')
                p.paragraph_format.left_indent = Inches(0.5)
                p.paragraph_format.right_indent = Inches(0.25)
                # 添加边框
                pPr = p._element.get_or_add_pPr()
                pBdr = OxmlElement('w:pBdr')
                pPr.append(pBdr)
                
                left_border = OxmlElement('w:left')
                left_border.set(qn('w:val'), 'single')
                left_border.set(qn('w:sz'), '12')
                left_border.set(qn('w:color'), '3498DB')
                pBdr.append(left_border)
        
        # 保存文档
        doc.save(output_path)
        return True
    
    def clean_html_tags(self, text):
        """清理HTML标签和编码问题"""
        if not text:
            return ""
        
        # 先清理编码问题
        text = self.clean_text_encoding(text)
        
        # 保留一些重要的格式标记
        text = re.sub(r'<b>(.*?)</b>', r'**\1**', text)
        text = re.sub(r'<i>(.*?)</i>', r'*\1*', text)
        text = re.sub(r'<font[^>]*>(.*?)</font>', r'\1', text)
        text = re.sub(r'<u>(.*?)</u>', r'\1', text)
        text = re.sub(r'<[^>]+>', '', text)  # 移除其他HTML标签
        return text
    
    def add_formatted_text(self, paragraph, text):
        """添加格式化文本到段落"""
        # 处理粗体文本
        parts = re.split(r'(\*\*.*?\*\*)', text)
        
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                # 粗体文本
                run = paragraph.add_run(part[2:-2])
                run.font.bold = True
                run.font.color.rgb = RGBColor(40, 167, 69)  # 绿色
            else:
                # 普通文本
                run = paragraph.add_run(part)
                run.font.name = 'Microsoft YaHei'
    
    def create_shading_element(self, color):
        """创建单元格阴影元素"""
        shading = OxmlElement('w:shd')
        shading.set(qn('w:val'), 'clear')
        shading.set(qn('w:color'), 'auto')
        shading.set(qn('w:fill'), color)
        return shading
    
    def convert(self, input_path, output_path, css_style="github", page_size="A4", output_format="pdf", log_callback=None):
        """转换Markdown文件为PDF或Word"""
        
        def log(message):
            if log_callback:
                log_callback(message)
            else:
                print(message)
        
        try:
            log(f"开始读取文件: {input_path}")
            
            # 读取Markdown文件，处理编码问题
            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    markdown_content = f.read()
            except UnicodeDecodeError:
                # 如果UTF-8解码失败，尝试其他编码
                try:
                    with open(input_path, 'r', encoding='gbk') as f:
                        markdown_content = f.read()
                    log("检测到GBK编码，已转换")
                except UnicodeDecodeError:
                    with open(input_path, 'r', encoding='utf-8', errors='replace') as f:
                        markdown_content = f.read()
                    log("使用UTF-8容错模式读取文件")
            
            # 清理文本编码问题
            markdown_content = self.clean_text_encoding(markdown_content)
            
            log("文件读取成功，开始预处理...")
            
            # 预处理内容
            processed_content = self.preprocess_markdown(markdown_content)
            
            log("预处理完成，开始转换为HTML...")
            
            # 转换为HTML
            html_content = self.markdown_to_html(processed_content)
            
            log("HTML转换完成，开始解析结构...")
            
            # 解析HTML为结构化数据
            elements = self.parse_html_content(html_content)
            
            log(f"结构解析完成，开始生成{output_format.upper()}文档...")
            
            # 根据输出格式选择转换方法
            if output_format.lower() == 'word' or output_format.lower() == 'docx':
                success = self.create_word_from_elements(elements, output_path)
            else:
                success = self.create_pdf_from_elements(elements, output_path, page_size)
            
            if success:
                log(f"{output_format.upper()}生成成功: {output_path}")
                
                # 检查文件是否生成
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path)
                    log(f"文件大小: {file_size / 1024:.2f} KB")
                    return True
                else:
                    log(f"错误: {output_format.upper()}文件未能成功生成")
                    return False
            else:
                return False
                
        except Exception as e:
            log(f"转换过程中出现错误: {str(e)}")
            import traceback
            log(f"详细错误信息: {traceback.format_exc()}")
            return False

if __name__ == "__main__":
    # 测试转换器
    converter = SimpleMarkdownToPDFConverter()
    print("Simple Markdown to PDF Converter Ready")