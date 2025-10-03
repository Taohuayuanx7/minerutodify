import os
import shutil
import PySimpleGUI as sg

# 基础URL变量，方便统一修改
BASE_IMAGE_URL = "http://192.168.90.69:8080/images"

def select_target_dir():
    """选择目标目录"""
    dir_path = sg.popup_get_folder("选择MD文件所在的根目录", title="选择目录")
    return dir_path if dir_path else None

def rename_md_by_dir(target_dir):
    """按子目录名重命名MD文件"""
    log = []
    for root, dirs, files in os.walk(target_dir):
        if root == target_dir:
            continue
        dir_name = os.path.basename(root)
        md_files = [f for f in files if f.lower().endswith(".md")]
        
        if not md_files:
            log.append(f"【跳过】{dir_name}：无MD文件")
            continue
        
        for md_file in md_files:
            old_path = os.path.join(root, md_file)
            new_path = os.path.join(root, f"{dir_name}.md")
            os.rename(old_path, new_path)
            log.append(f"【重命名】{old_path} → {new_path}")
    return log

def replace_md_images_path(target_dir, new_str):
    """替换MD中“images”为自定义newstr"""
    log = []
    old_str = "images"
    if not new_str.strip():
        log.append("【错误】自定义URL不能为空！")
        return log
    
    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.lower().endswith(".md"):
                md_path = os.path.join(root, file)
                with open(md_path, "r", encoding="utf-8") as f:
                    content = f.read()
                if old_str not in content:
                    log.append(f"【无匹配】{md_path}：未找到{old_str}")
                    continue
                with open(md_path, "w", encoding="utf-8") as f:
                    f.write(content.replace(old_str, new_str))
                log.append(f"【替换完成】{md_path}（替换为：{new_str}）")
    return log

def collect_images_to_all(target_dir):
    """汇总图片到allimages"""
    log = []
    allimages_dir = os.path.join(target_dir, "allimages")
    if not os.path.exists(allimages_dir):
        os.makedirs(allimages_dir)
        log.append(f"【创建目录】{allimages_dir}")
    
    for root, dirs, _ in os.walk(target_dir):
        if "allimages" in root or "allmd" in root:  # 同时跳过allmd目录
            continue
        if "images" in dirs:
            src_images_dir = os.path.join(root, "images")
            for img_name in os.listdir(src_images_dir):
                src_img = os.path.join(src_images_dir, img_name)
                dest_img = os.path.join(allimages_dir, img_name)
                if os.path.exists(dest_img):
                    log.append(f"【跳过】{dest_img}：文件已存在")
                    continue
                shutil.copy2(src_img, dest_img)
                log.append(f"【复制图片】{src_img} → {dest_img}")
    return log

def collect_md_to_all(target_dir):
    """汇总所有MD文件到allmd目录"""
    log = []
    allmd_dir = os.path.join(target_dir, "allmd")
    if not os.path.exists(allmd_dir):
        os.makedirs(allmd_dir)
        log.append(f"【创建目录】{allmd_dir}")
    
    for root, _, files in os.walk(target_dir):
        # 跳过allmd和allimages目录本身
        if "allmd" in root or "allimages" in root:
            continue
        
        for file in files:
            if file.lower().endswith(".md"):
                src_md = os.path.join(root, file)
                # 获取源文件所在目录名，用于重命名避免冲突
                src_dir_name = os.path.basename(os.path.dirname(src_md))
                # 构造目标文件名，格式：目录名_原文件名.md
                dest_md_name = f"{src_dir_name}_{file}"
                dest_md = os.path.join(allmd_dir, dest_md_name)
                
                if os.path.exists(dest_md):
                    log.append(f"【跳过】{dest_md}：文件已存在")
                    continue
                
                shutil.copy2(src_md, dest_md)
                log.append(f"【复制MD】{src_md} → {dest_md}")
    
    return log

def main():
    # 界面布局
    layout = [
        [sg.Text("MD文件批量处理器", font=("Arial", 14, "bold"), justification="center")],
        # 自定义URL输入行，默认使用基础URL变量
        [
            sg.Text("自定义替换URL：", size=(12, 1)),
            sg.Input(
                default_text=BASE_IMAGE_URL,  # 使用基础URL变量作为默认值
                size=(50, 1), 
                key="-CUSTOM_NEWSTR-",
                tooltip="输入要替换“images”的目标URL"
            )
        ],
        # 功能按钮与日志区
        [
            sg.Column([
                [sg.Button("1. 选择目标目录", size=(15, 2), key="-SELECT_DIR-")],
                [sg.Button("2. MD按目录名重命名", size=(15, 2), key="-RENAME_MD-", disabled=True)],
                [sg.Button("3. 替换images路径", size=(15, 2), key="-REPLACE_PATH-", disabled=True)],
                [sg.Button("4. 汇总图片到allimages", size=(15, 2), key="-COLLECT_IMG-", disabled=True)],
                [sg.Button("5. 汇总MD到allmd", size=(15, 2), key="-COLLECT_MD-", disabled=True)],  # 新增按钮
                [sg.Button("清空日志", size=(15, 2), key="-CLEAR_LOG-")]
            ], pad=(10, 20)),
            sg.Column([
                [sg.Multiline(size=(60, 20), key="-LOG-", disabled=True, font=("Arial", 10))]
            ], pad=(10, 20))
        ]
    ]

    window = sg.Window("MD文件工具（增强版）", layout, resizable=True)
    target_dir = None

    while True:
        event, values = window.read()
        if event == sg.WIN_CLOSED:
            break
        
        # 1. 选择目录
        if event == "-SELECT_DIR-":
            target_dir = select_target_dir()
            if target_dir:
                sg.popup(f"已选择目录：\n{target_dir}", title="选择成功")
                # 启用所有功能按钮
                window["-RENAME_MD-"].update(disabled=False)
                window["-REPLACE_PATH-"].update(disabled=False)
                window["-COLLECT_IMG-"].update(disabled=False)
                window["-COLLECT_MD-"].update(disabled=False)  # 启用新增按钮
                window["-LOG-"].print(f"[INFO] 已选择目标目录：{target_dir}\n")
        
        # 2. 重命名MD
        elif event == "-RENAME_MD-":
            log = rename_md_by_dir(target_dir)
            for line in log:
                window["-LOG-"].print(line)
            window["-LOG-"].print("[完成] MD文件重命名操作结束\n")
        
        # 3. 替换路径（读取自定义URL）
        elif event == "-REPLACE_PATH-":
            custom_newstr = values["-CUSTOM_NEWSTR-"]
            log = replace_md_images_path(target_dir, custom_newstr)
            for line in log:
                window["-LOG-"].print(line)
            window["-LOG-"].print("[完成] MD路径替换操作结束\n")
        
        # 4. 汇总图片
        elif event == "-COLLECT_IMG-":
            log = collect_images_to_all(target_dir)
            for line in log:
                window["-LOG-"].print(line)
            window["-LOG-"].print("[完成] 图片汇总操作结束\n")
        
        # 5. 汇总MD文件（新增功能）
        elif event == "-COLLECT_MD-":
            log = collect_md_to_all(target_dir)
            for line in log:
                window["-LOG-"].print(line)
            window["-LOG-"].print("[完成] MD文件汇总操作结束\n")
        
        # 清空日志
        elif event == "-CLEAR_LOG-":
            window["-LOG-"].update("")

    window.close()

if __name__ == "__main__":
    main()
    