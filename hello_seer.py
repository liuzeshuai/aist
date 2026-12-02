import os
import datetime
import platform

def main():
    print("=" * 40)
    print("Welcome to SeerAI 4.7.1 Environment")
    print("=" * 40)
    
    # 打印当前时间
    now = datetime.datetime.now()
    print(f"Current Time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 打印系统信息
    print(f"Operating System: {platform.system()} {platform.release()}")
    print(f"Python Version: {platform.python_version()}")
    
    # 打印当前目录下的文件列表
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"\nFiles in {current_dir}:")
    try:
        files = os.listdir(current_dir)
        for file in files:
            print(f"- {file}")
    except Exception as e:
        print(f"Error listing files: {e}")
    
    print("=" * 40)

if __name__ == "__main__":
    main()
