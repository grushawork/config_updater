import json
import os
import sys
import yaml

from lxml import etree

import rclpy
import rclpy.logging
from rclpy.node import Node


def parse_xacro_properties(xml_file):
    tree = etree.parse(xml_file)
    root = tree.getroot()
    properties = []

    for property in root.findall('.//{http://www.ros.org/wiki/xacro}property'):
        name = property.get('name')
        value = property.get('value')
        properties.append({'name': name, 'value': value})

    return properties


def update_xacro_properties(filename, update_data):
    tree = etree.parse(filename)
    root = tree.getroot()

    for obj, attrs in update_data.items():
        for attr_name, attr_value in attrs.items():
            property = root.find(f".//{{http://www.ros.org/wiki/xacro}}property[@name='{obj}_{attr_name}']")

            if property is not None:
                property.set('value', attr_value)
            else:
                print(f'There\'s no such property: {obj}_{attr_name}')
    
    tree.write(filename, pretty_print=True, xml_declaration=True, encoding='UTF-8')


def update_yaml_properties(filename, update_data):
    import yaml

    with open(filename, 'r', encoding='utf-8') as file:
        config = yaml.safe_load(file)

    try:
        config['wheel_separation'] = update_data['left_wheel']['y'] - update_data['left_wheel']['y']
        config['wheel_radius'] = update_data['left_wheel']['radius']
        if update_data['left_wheel']['radius'] != update_data['right_wheel']['radius']:
            print(f'WARNING: Wheels\' radiuses are not equal.')
    except:
        print(f'WARNING: No properties required in update data.')

    with open('config.yaml', 'w', encoding='utf-8') as file:
        yaml.dump(config, filename, default_flow_style=False, allow_unicode=True)



class ConfigUpdaterJSONNode(Node):
    def __init__(self):
        super().__init__('config_updater_json')

        filename = ''

        try:
            xacro_file = sys.argv[1]
        except:
            rclpy.logging.get_logger('config_updater').error('No argument passed. Path to xacro-file expected.')
            rclpy.shutdown()
            return

        try:
            yaml_file = sys.argv[2]
        except:
            rclpy.logging.get_logger('config_updater').error('No argument passed. Path to yaml-file expected.')
            rclpy.shutdown()
            return

        while True:
            print('To update a property value, press Enter')
            input()
            os.system('clear')

            print('Enter JSON-file name to update xacro-file properties: ', end='')
            json_update_filename = input()

            if not json_update_filename:
                print('File name cannot be empty, try again')
                continue

            try:
                with open(json_update_filename, 'r') as file:
                    update_data = json.load(file)
            except FileNotFoundError:
                print(f'Error: The file "{json_update_filename}" was not found.')
                continue
            except json.JSONDecodeError:
                print('Error: Could not decode JSON from the file.')
                continue

            update_xacro_properties(xacro_file, update_data)
            update_yaml_properties(yaml_file, update_data)
            print('\nUpdated successfully\n')


def main(args=None):
    try:
        rclpy.init(args=args)
        node = ConfigUpdaterJSONNode()
        rclpy.spin(node)
        node.destroy_node()
        rclpy.shutdown()
    except KeyboardInterrupt:
        rclpy.logging.get_logger('config_updater').info('Keyboard Interrupt')


if __name__ == '__main__':
    main()
