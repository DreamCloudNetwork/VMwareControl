import paramiko
import re
import tkinter as tk
import os
from typing import List
from ui import ServerManagementGUI

trans = None
# 创建 SSH 客户端实例
ssh = paramiko.SSHClient()

# 自动添加主机到 known_hosts 文件
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

def run_ssh_command(command):

    print("执行命令:",command)

    # 执行远程命令
    stdin, stdout, stderr = ssh.exec_command(command)

    # 获取命令输出
    output = stdout.read().decode() # 标准输出
    error = stderr.read().decode() # 错误输出

    print("执行命令结果：","stdout:",output,"stderr:",error)

    return output,error
    if error:
        print("Error:")
        print(error)

def get_vmids():
    output,error=run_ssh_command("vim-cmd vmsvc/getallvms")
    # 使用正则表达式提取每行开头的数字（Vmid）
    vmids = re.findall(r'^\s*(\d+)', output, re.MULTILINE)
    # 转换为整数列表
    vmids = [int(vmid) for vmid in vmids]
    return vmids

def get_vm_power_status(vmid):
    if app.get_power_status.get():
        text,error = run_ssh_command(f"vim-cmd vmsvc/power.getstate {vmid}")
        status = re.search(r'\b(powered\s+(on|off)|on|off)\b', text, re.I)
        status = status.group(2) or status.group(1) if status else None
        return status
    else:
        return "Unknown"

def get_exsi_volumes():
    s,err = run_ssh_command("df")
    vmfs_mounts = tuple(line.split()[-1]                      # 最后一列
                    for line in s.splitlines()[1:]        # 跳过表头
                    if line.startswith('VMFS'))
    return vmfs_mounts

def get_vmx_files():
    vmx_files = []
    for volume in get_exsi_volumes():
        s,err = run_ssh_command(f'find {volume}/ -type f -name "*.vmx"')
        for line in s.splitlines():
            vmx_files.append(line)
    return tuple(vmx_files)

def reg_vm(vmx_file_path):
    #return run_ssh_command(f"vim-cmd solo/registervm {vmx_file_path} {os.path.splitext(os.path.basename(vmx_file_path))[0]}")
    return run_ssh_command(f"vim-cmd solo/registervm {vmx_file_path} {os.path.splitext(os.path.basename(vmx_file_path))[0]}")

def get_vm_data():
    s,error=run_ssh_command("vim-cmd vmsvc/getallvms")
    # 去掉表头，只留数据行
    lines = s.splitlines()[1:]

    # 每行按“≥2 个连续空格”切 6 段,并加上电源状态的一段
    pat = re.compile(r'\s{2,}')
    rows = [tuple(pat.split(line, 5)) for line in lines]
    rows = [(int(r[0]), r[1], get_vm_power_status(r[0]), r[2], r[3], r[4], r[5]) for r in rows]
    return rows


def get_command(vmid,command):
    aviliable_commands = {"reboot":"vim-cmd vmsvc/power.reboot",
                        "start":"vim-cmd vmsvc/power.on",
                        "poweroff":"vim-cmd vmsvc/power.off"
                        }
    return f"{aviliable_commands[command]} {vmid}"

def main():
    global app
    root = tk.Tk()
    root.title("VM批量操作")

    # 方式1：提供回调
    def my_handler(left: List[str], right: str):
        print("回调收到 ->", left, right)
        for vm in left:
            print("希望执行命令 ->",get_command(vm,right))
            run_ssh_command(get_command(vm,right))

    app = ServerManagementGUI(root,connect_server, lambda: trans.close() if trans else str(1), get_vmids, get_vm_data, get_command, run_ssh_command, get_vmx_files, reg_vm)
    root.mainloop()

def connect_server(hostname,port,username,password):
    global trans,ssh
    try:
        # 建立连接
        trans = paramiko.Transport((hostname, int(port)))
        trans.connect(username=username, password=password)

        # 将sshclient的对象的transport指定为以上的trans
        ssh = paramiko.SSHClient()
        ssh._transport = trans # type: ignore
        return True
    except paramiko.ssh_exception.SSHException:
        return False

if __name__ == "__main__":
    try:
        
        main()

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        # 关闭连接
        if trans:
            trans.close()
