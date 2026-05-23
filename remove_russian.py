import os
import re

files_to_check = [
    'c:/Users/Nurym/Desktop/school_app/database/courses_dao.py',
    'c:/Users/Nurym/Desktop/school_app/database/db_manager.py',
    'c:/Users/Nurym/Desktop/school_app/database/registrations_dao.py',
    'c:/Users/Nurym/Desktop/school_app/database/students_dao.py',
    'c:/Users/Nurym/Desktop/school_app/database/teachers_dao.py'
]

pattern = re.compile(r'[А-Яа-яЁё]')

for path in files_to_check:
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    def repl_docstring(m):
        if pattern.search(m.group(0)):
            return '\"\"\"Removed.\"\"\"'
        return m.group(0)
        
    content = re.sub(r'\"\"\"[\s\S]*?\"\"\"', repl_docstring, content)
    
    def repl_comment(m):
        if pattern.search(m.group(0)):
            cleaned = re.sub(r'[А-Яа-яЁё]+', '', m.group(0))
            return cleaned
        return m.group(0)
        
    content = re.sub(r'#.*', repl_comment, content)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

print('Cleaned files.')
