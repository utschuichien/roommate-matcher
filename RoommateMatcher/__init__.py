try:
	import pymysql

	pymysql.version_info = (2, 2, 2, "final", 0)
	pymysql.install_as_MySQLdb()
except ModuleNotFoundError:
	# Dùng mysqlclient nếu PyMySQL chưa được cài.
	pass