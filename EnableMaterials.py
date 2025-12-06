# -*- coding: utf-8 -*-
from datetime import datetime
import logging

import oracledb

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 初始化 oracledb Thick Mode（支持旧版本 Oracle 服务器）
try:
    oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_11_2")
    logging.info(f"oracledb 版本: {oracledb.version}")
    logging.info("使用 Thick Mode - Oracle Instant Client 11.2")
except Exception as e:
    logging.error(f"初始化 Oracle Client 失败: {e}")
    logging.info("尝试使用环境变量 ORACLE_HOME 中的 Oracle Client")

connection_info = {  # 示例连接信息，实际使用中需要根据实际情况进行修改
    "host": "192.168.80.90:1521",
    "user": "dhnc65",
    "password": "dhnc65",
    "service_name": "ORCL",
}


def execute_sql(code_str):
    connection = None
    try:
        # 从 connection_info 中获取各项参数，设置默认值
        host = connection_info.get("host")
        user = connection_info.get("user")
        password = connection_info.get("password")
        service_name = connection_info.get("service_name")
        
        logging.info(f"正在连接数据库: {user}@{host}/{service_name}")
        # database = connection_info.get("database")
        # port = connection_info.get("port", 3306)
        # charset = connection_info.get("charset", "utf8mb4")

        # 使用 oracledb Thin Mode 建立连接
        connection = oracledb.connect(
            user=user,
            password=password,
            dsn=f"{host}/{service_name}"
        )
        if connection is None:
            error_msg = "连接失败"
            logging.error(error_msg)
            return {"success": False, "error": error_msg}
        
        logging.info("数据库连接成功")
        
        codes = code_str.replace('，', ',').replace(' ', '').replace('需启用', '')
        code_list = [list([code]) for code in codes.split(',')]
        proc_name = "proc_enable_material"
        current_date = datetime.now().strftime("%Y-%m-%d")

        logging.info(f"准备插入 {len(code_list)} 条记录: {code_list}")

        for i in code_list:
            i.append(current_date)
            print(i)

        cursor = connection.cursor()
        cursor.executemany("INSERT INTO pre_enable_material(code, rq, is_en)  VALUES (:1,:2, '0')", code_list)
        rows_inserted = cursor.rowcount  # 保存插入的行数
        logging.info(f"插入完成，受影响行数: {rows_inserted}")
        
        cursor.callproc(proc_name, [current_date])
        logging.info(f"存储过程 {proc_name} 调用成功")
        
        connection.commit()
        logging.info(f"事务提交成功，总计处理 {rows_inserted} 行")

        # with connection.cursor() as cursor:
        #     cursor.executemany("INSERT INTO pre_enable_material(code, rq, is_en)  VALUES (:1,:2, '0')", code_list)
        #     cursor.callproc(proc_name, [current_date])
        #     # cursor.execute(sql)
        #     # # 判断是否为 SELECT 查询语句
        #     # if sql.strip().lower().startswith("select"):
        #     #     result = cursor.fetchall()
        #     # else:
        #     #     connection.commit()  # 非查询语句需要提交事务
        #     result = cursor.rowcount  # 返回受影响的行数

        return {"success": True, "rows_affected": rows_inserted}

    except oracledb.DatabaseError as e:
        if connection:
            connection.rollback()
        
        # 尝试获取更详细的错误信息
        try:
            error, = e.args
            error_code = error.code if hasattr(error, 'code') else 'Unknown'
            error_message = error.message if hasattr(error, 'message') else str(error)
            error_msg = f"数据库错误 [代码: {error_code}]: {error_message}"
        except:
            # 如果无法解析错误对象，直接使用原始异常信息
            error_msg = f"数据库错误: {str(e)}"
        
        print("Error executemany_query query:", e)
        logging.error(error_msg)
        logging.error(f"完整异常信息: {repr(e)}")
        return {"success": False, "error": error_msg}
    
    except Exception as e:
        if connection:
            connection.rollback()
        error_msg = f"未知错误: {str(e)}"
        logging.error(error_msg)
        return {"success": False, "error": error_msg}

    finally:
        if connection:
            connection.close()
