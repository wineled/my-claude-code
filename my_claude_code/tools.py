# -*- coding: utf-8 -*-
"""
代码工具集
"""
import os
import re
import json
from typing import Dict, List, Optional
from pathlib import Path


class CodeTools:
    """代码相关工具"""
    
    @staticmethod
    def read_file(filepath: str) -> str:
        """读取文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"错误: 无法读取文件 - {str(e)}"
    
    @staticmethod
    def write_file(filepath: str, content: str) -> str:
        """写入文件"""
        try:
            # 确保目录存在
            dir_path = os.path.dirname(filepath)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"成功: 已写入 {filepath}"
        except Exception as e:
            return f"错误: 无法写入文件 - {str(e)}"
    
    @staticmethod
    def list_files(directory: str = ".", pattern: str = "*") -> List[str]:
        """列出文件"""
        try:
            path = Path(directory)
            files = list(path.glob(pattern))
            return [str(f) for f in files if f.is_file()]
        except Exception as e:
            return [f"错误: {str(e)}"]
    
    @staticmethod
    def analyze_code(code: str) -> Dict:
        """分析代码"""
        lines = code.split('\n')
        result = {
            "total_lines": len(lines),
            "code_lines": sum(1 for line in lines if line.strip() and not line.strip().startswith('#')),
            "comment_lines": sum(1 for line in lines if line.strip().startswith('#')),
            "blank_lines": sum(1 for line in lines if not line.strip()),
            "functions": len(re.findall(r'def\s+\w+\s*\(', code)),
            "classes": len(re.findall(r'class\s+\w+', code)),
            "imports": len(re.findall(r'^import\s+|^from\s+', code, re.MULTILINE)),
        }
        return result
    
    @staticmethod
    def extract_functions(code: str) -> List[Dict]:
        """提取函数"""
        functions = []
        pattern = r'def\s+(\w+)\s*\((.*?)\)(?:\s*->\s*(.+?))?:'
        
        for match in re.finditer(pattern, code):
            functions.append({
                "name": match.group(1),
                "args": match.group(2),
                "return_type": match.group(3) or "None"
            })
        
        return functions
    
    @staticmethod
    def extract_classes(code: str) -> List[Dict]:
        """提取类"""
        classes = []
        pattern = r'class\s+(\w+)(?:\((.*?)\))?:'
        
        for match in re.finditer(pattern, code):
            classes.append({
                "name": match.group(1),
                "bases": match.group(2) or ""
            })
        
        return classes
    
    @staticmethod
    def generate_docstring(code: str) -> str:
        """生成文档字符串"""
        functions = CodeTools.extract_functions(code)
        classes = CodeTools.extract_classes(code)
        
        doc = ["# 代码文档\n"]
        
        if classes:
            doc.append("## 类\n")
            for cls in classes:
                doc.append(f"- {cls['name']}")
                if cls['bases']:
                    doc.append(f"  (继承: {cls['bases']})")
        
        if functions:
            doc.append("\n## 函数\n")
            for func in functions:
                doc.append(f"- {func['name']}({func['args']}) -> {func['return_type']}")
        
        return '\n'.join(doc)


class ProjectTools:
    """项目相关工具"""
    
    @staticmethod
    def get_project_structure(root_dir: str = ".", max_depth: int = 3) -> str:
        """获取项目结构"""
        lines = []
        root_path = Path(root_dir).resolve()
        
        def walk(path: Path, prefix: str = "", depth: int = 0):
            if depth > max_depth:
                return
            
            items = sorted(path.iterdir(), key=lambda x: (not x.is_file(), x.name))
            
            # 过滤掉不需要的目录
            skip_dirs = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', 'dist', 'build'}
            items = [item for item in items if item.name not in skip_dirs]
            
            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                current_prefix = "└── " if is_last else "├── "
                lines.append(f"{prefix}{current_prefix}{item.name}")
                
                if item.is_dir():
                    next_prefix = prefix + ("    " if is_last else "│   ")
                    walk(item, next_prefix, depth + 1)
        
        lines.append(f"{root_path.name}/")
        walk(root_path)
        
        return '\n'.join(lines)
    
    @staticmethod
    def find_files(keyword: str, directory: str = ".") -> List[str]:
        """搜索文件"""
        results = []
        path = Path(directory)
        
        for file in path.rglob("*"):
            if file.is_file() and keyword.lower() in file.name.lower():
                results.append(str(file))
        
        return results
    
    @staticmethod
    def count_lines(directory: str = ".", extensions: List[str] = None) -> Dict:
        """统计代码行数"""
        if extensions is None:
            extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs']
        
        stats = {
            "total_files": 0,
            "total_lines": 0,
            "code_lines": 0,
            "comment_lines": 0,
            "blank_lines": 0,
        }
        
        path = Path(directory)
        
        for ext in extensions:
            for file in path.rglob(f"*{ext}"):
                if file.is_file():
                    try:
                        with open(file, 'r', encoding='utf-8') as f:
                            content = f.read()
                            analysis = CodeTools.analyze_code(content)
                            
                            stats["total_files"] += 1
                            stats["total_lines"] += analysis["total_lines"]
                            stats["code_lines"] += analysis["code_lines"]
                            stats["comment_lines"] += analysis["comment_lines"]
                            stats["blank_lines"] += analysis["blank_lines"]
                    except:
                        pass
        
        return stats
