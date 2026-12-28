# 可选的单设备 HTTPS 收件箱

仅用蓝牙和本地围栏时可以忽略本目录。这里提供标准 Python WSGI 应用，未启动进程、创建域名或开放任何端口。每个实例只服务一台定位器，保存最新上报及最近一条控制密文。没有轨迹库、账户系统或推送服务。

## 准备

1. 只将 index.html 部署至自己可信的 HTTPS 静态站点，建议静态页与接口同源。不要将项目目录整体放进网站。生产运行由持有服务器和域名的用户自行安排。
2. 在网页的“设备”页创建设备密钥，填入形如 `https://你的域名/v1/latest` 的实际接口地址。若使用国际化域名则填 ASCII 域名。下载 device.lua、access.json，并备份设备密钥。配套文件必须出自同一把密钥。
3. 将 device.lua 和验证该地址所需的 PEM 证书 server_ca.crt 随设备程序烧录。将 access.json 单独保存到服务账户可读写的私有目录，限制目录及文件权限，该目录里会生成 latest.json。access.json 只包含两枚不同的访问令牌，接收程序无需主密钥。
4. 应用使用 Python 3.10 及以上的标准库。下面的命令仅在明确执行时启动本机开发服务器，绑定 127.0.0.1 的 8071 端口。用 Ctrl+C 停止。

```bash
python3 receiver.py /path/to/private/access.json
```

实际部署需用可信 HTTPS 网关将精确路径 /v1/latest 转发给 WSGI 服务，保留 Authorization 和请求体，禁用缓存，不重定向。生产环境应使用合适的 WSGI 容器和单写入实例，限制体积、超时和访问速率。不要将调试服务器直接暴露在公网。不要在日志中记录 Authorization 或定位数据。若设备无法核验服务端证书，应修正 CA、域名、时钟或证书链，不要关闭验证。

若静态页和服务的 HTTPS 来源不同，可指定唯一的网页来源，例如 `--origin https://pet.example.org`。不含路径和结尾斜杠。不对 file:// 页面的空来源授权。网页在安全上下文中才可使用 Web Crypto 和蓝牙。

## 接口

| 方法 | 认证 | 请求与返回 |
|---|---|---|
| POST /v1/latest | Bearer 加 upload 值 | Content-Type 为 text/plain，正文为单行 MT1 的 R 帧，无换行。204 表示已写入且无指令。200 携带 command 密文。新记录原子替换旧记录 |
| PUT /v1/latest | Bearer 加 upload 值 | text/plain，单行 C 帧。202 表示已排队。仅保留最新指令，服务端两小时内重复投递 |
| GET /v1/latest | Bearer 加 read 值 | 返回含 frame 和 received 的 JSON。received 为服务器收到时的 Unix 秒。无记录返回 404，认证失败 401 |
| OPTIONS /v1/latest | 无 | 只对配置匹配的来源允许带 Authorization 的 GET、PUT 跨域预检 |

服务只能检查令牌和外层格式，无法证明有效位置或防止写入令牌持有人用旧帧覆盖新帧。页面会验证消息鉴别码，显示接收时间和定位年龄。远程结果代表最近一次收到的快照，失锁、时钟偏差和重传都会影响其新鲜度。发现凭据泄漏时更新网页、设备和服务端三处的配对资料，并清除旧密文。离线联测见 [验证记录](../validation/README.md)。

反代需允许 PUT，私有目录须允许写 pending.json。单实例串行处理。使用可信 HTTPS 与准确的 UTC 时钟。页面用主密钥生成 C 帧，含 v=1、签发秒 at 和 find 或 auto。固件校验消息和两小时期限，拒绝超前超过 60 秒或不晚于已接受时间的命令，持久保存最近 at。下次 R 帧里的 ack 与签发时间相同表示已接受。finding 表示快照时的限时状态。控制密文过期后不再随响应发送，文件在下一次指令时覆盖。停用时清理私有目录。无主动唤醒能力。
