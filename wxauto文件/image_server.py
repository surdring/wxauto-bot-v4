from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os

# 设置图片文件夹路径
IMAGE_DIR = "/home/zhengxueen/dify1.3/liming-agent/gewe/images"  # 替换为你的实际图片文件夹路径
PORT = 1234

# 确保切换到图片目录
os.chdir(IMAGE_DIR)

# 创建服务器
handler = SimpleHTTPRequestHandler
server = ThreadingHTTPServer(('127.0.0.1', PORT), handler)

print(f"图片服务已启动，访问地址: http://localhost:{PORT}/")
print("按Ctrl+C停止服务")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\n服务已停止")
    server.server_close()