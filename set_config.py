import pandas as pd
from jinja2 import Template
from concurrent.futures import ThreadPoolExecutor, ALL_COMPLETED, wait
import netmiko
import yaml
import os
from getpass import getpass
from setup_logger import logger
from config import settings
from typing import Optional, Dict


def load_template_yml(file_template: str) -> dict:
    with open(file_template, 'r') as template_file:
        template = yaml.safe_load(template_file)
    return template



def prepare_data(row: pd.Series, variables: Optional[Dict[str, str]]) -> Optional[dict]:
    if variables is not None:
        return {template_var: row[column] for template_var, column in variables.items()}

def save_current_configuration(sysname: str, ip_address: str, output: str) -> bool:
    if 'successfully' in output:
        logger.info(f"{sysname} ({ip_address}) save config successfully")
        return True

    return False

def change_config(sysname, ip_address, user, password, data, template) -> None:
    parameters = {
        'device_type': 'huawei',
        'host': ip_address,
        'username': user,
        'password': password,
        'port': 22
    }

    connection = None

    if data is not None:
        commands = template.render(data).split("\n")
    else:
        commands = template.render().split("\n")

    try:
        connection = netmiko.ConnectHandler(**parameters)

        logger.info(f"{sysname} ({ip_address}) connect successfully")

        connection.enable()
        output = connection.send_config_set(commands)

        if 'error' in output.lower():
            logger.error(f"Error in output ({ip_address}) : {output}")
        else:
            output = connection.save_config()
            if not save_current_configuration(sysname, ip_address, output):
                if 'error' in output.lower():
                    logger.error(f"{sysname} ({ip_address}) cannot save config")
                else:        
                    output = connection.send_command_timing('Y')
                    if not save_current_configuration(sysname, ip_address, output):
                        logger.error(f"{sysname} ({ip_address}) cannot save config")

    except Exception as exp:
        logger.error(f'Exception during connection {sysname} ({ip_address}): {exp}')
    
    finally:
        if connection is not None:
            connection.disconnect()
            logger.info(f"{sysname} ({ip_address}) disconnect")



def set_config(config_template: str, df: pd.DataFrame) -> None:
    yaml_config_filename = f'template_variables/{config_template}.yml'

    if os.path.isfile(yaml_config_filename):

        config_variables = load_template_yml(yaml_config_filename)


        with open(config_variables['template_filename'], 'r') as file:
            template_content = file.read()
        

        template = Template(template_content)

        try:
           
            user = input('Enter username:   ')
            password = getpass('Enter password:   ')
            
            i = input('Continue?(Y/n)   ')

            if i.lower() == 'y':
                with ThreadPoolExecutor(max_workers=settings.max_workers) as executor:
                    future_list = [executor.submit(change_config, row[config_variables['mgmt_sysname']], row[config_variables['mgmt_ip']], user, password, prepare_data(row, config_variables['data']), template) for _, row in df.iterrows()]
                    wait(future_list, return_when=ALL_COMPLETED)
        except Exception as exp:
            logger.error(f'Exception during parsing dataframe: {exp}')


    else:
        logger.error(f'Cannot find {yaml_config_filename}')

