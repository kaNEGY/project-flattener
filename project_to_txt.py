import os
import argparse

# Список директорий, которые следует исключить из обхода
DEFAULT_EXCLUDE_DIRS = {
    '.git',
    '.idea',
    '.vscode',
    '__pycache__',
    'venv',
    '.venv',
    'node_modules',
    'build',
    'dist',
    'env'
}

# Список файлов, которые следует исключить
DEFAULT_EXCLUDE_FILES = {
    '.DS_Store',
    'package-lock.json',
}

# Расширения файлов, которые считаются текстовыми по умолчанию
# Можно добавить любые другие, например .java, .cpp, .cs и т.д.
TEXT_FILE_EXTENSIONS = {
    '.py', '.txt', '.md', '.json', '.html', '.css', '.js', '.ts', '.jsx', '.tsx',
    '.xml', '.yaml', '.yml', '.ini', '.cfg', '.sh', '.bat', '.sql', '.dockerfile',
    'Dockerfile', '.gitignore', '.env', '.csv'
}

def is_binary(filepath):
    """
    Проверяет, является ли файл бинарным.
    Читает первые 1024 байта и ищет нулевой байт, что характерно для бинарных файлов.
    """
    try:
        with open(filepath, 'rb') as f:
            chunk = f.read(1024)
            return b'\0' in chunk
    except IOError:
        return True # Если не можем прочитать, считаем бинарным

def flatten_project_to_txt(project_path, output_file, exclude_dirs=None, exclude_files=None):
    """
    Собирает все текстовые файлы проекта в один .txt файл.
    """
    if exclude_dirs is None:
        exclude_dirs = DEFAULT_EXCLUDE_DIRS
    if exclude_files is None:
        exclude_files = DEFAULT_EXCLUDE_FILES

    # Нормализуем путь к проекту
    project_path = os.path.abspath(project_path)
    
    if not os.path.isdir(project_path):
        print(f"Ошибка: Директория '{project_path}' не найдена.")
        return

    print(f"Начинаю сборку проекта из директории: {project_path}")
    print(f"Файл для вывода: {output_file}")
    
    # Открываем файл для записи с кодировкой UTF-8
    with open(output_file, 'w', encoding='utf-8') as outfile:
        # Рекурсивно обходим все директории и файлы
        for root, dirs, files in os.walk(project_path, topdown=True):
            # Исключаем нежелательные директории из дальнейшего обхода
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for filename in files:
                # Исключаем нежелательные файлы
                if filename in exclude_files:
                    continue

                file_path = os.path.join(root, filename)
                
                # Проверяем, является ли файл текстовым по расширению и содержимому
                _, ext = os.path.splitext(filename)
                if ext.lower() not in TEXT_FILE_EXTENSIONS and filename not in TEXT_FILE_EXTENSIONS:
                    continue # Пропускаем файлы с неподходящими расширениями
                
                if is_binary(file_path):
                    print(f"Пропускаю бинарный файл: {file_path}")
                    continue

                # Получаем относительный путь для красивого отображения
                relative_path = os.path.relpath(file_path, project_path)

                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as infile:
                        content = infile.read()
                        
                        # Записываем заголовок с информацией о файле
                        outfile.write(f"--- НАЧАЛО ФАЙЛА: {relative_path} ---\n\n")
                        # Записываем содержимое файла
                        outfile.write(content)
                        # Добавляем разделитель для наглядности
                        outfile.write(f"\n\n--- КОНЕЦ ФАЙЛА: {relative_path} ---\n\n")
                        outfile.write("="*80 + "\n\n")
                        
                        print(f"Добавлен файл: {relative_path}")

                except Exception as e:
                    print(f"Не удалось прочитать файл {file_path}: {e}")

    print(f"\nПроект успешно собран в один файл: {output_file}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description="Скрипт для сборки всех текстовых файлов проекта в один .txt файл для анализа нейросетями.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        'project_path',
        type=str,
        help="Путь к директории проекта, который нужно обработать."
    )
    parser.add_argument(
        'output_file',
        type=str,
        help="Путь и имя конечного .txt файла."
    )
    
    args = parser.parse_args()
    
    flatten_project_to_txt(args.project_path, args.output_file)