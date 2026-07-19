# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
import configparser
import os.path as path


def get_config() -> configparser.ConfigParser:
    config = configparser.ConfigParser()
    config_path = path.abspath(path.join(path.dirname(__file__), 'gt_process.ini'))
    config.read(config_path, encoding='utf-8')
    return config


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    pass
