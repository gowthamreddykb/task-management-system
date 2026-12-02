try:
    import pymysql
    # Satisfy Django's mysqlclient version check (>= 1.4.3) when using PyMySQL
    if getattr(pymysql, 'version_info', (0,)) < (1, 4, 3):
        pymysql.version_info = (1, 4, 6, 'final', 0)
    pymysql.install_as_MySQLdb()
except ImportError:
    pass
