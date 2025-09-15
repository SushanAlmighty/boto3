from dotenv import load_dotenv
import boto3
import os

load_dotenv()

def main():

    # Instantiate boto3 resource for ec2

    ec2 = boto3.resource('ec2')
    instance_name = os.environ['INSTANCE_NAME']

    # Creating var. to store instance_id
    instance_id = None

    # Check if required instance exists
    # and only work with the instance that hasn't been terminated

    instances = ec2.instances.all()
    instance_exists = False

    for instance in instances:
        for tag in instance.tags:
            if tag['Key'] == 'Name' and tag['Value'] == instance_name and instance.state['Name'] != 'terminated':
                instance_exists = True
                instance_id = instance.id
                print(f"An instance named '{instance_name}' with id '{instance_id}' already exists.")
                break
        
        if instance_exists:
            break

    # Launch an EC2 instance if it doesn't exist
    if not instance_exists:
        print(f"Instance named '{instance_name}' does not exist. Creating now...")
        new_instance = ec2.create_instances(
            ImageId='ami-00ca32bbc84273381',
            MinCount=1,
            MaxCount=1,
            InstanceType='t2.micro',
            KeyName='us-east-1-kp',
            TagSpecifications=[
                {
                    'ResourceType': 'instance',
                    'Tags': [
                        {
                            'Key': 'Name',
                            'Value': instance_name
                        }
                    ]
                }
            ]
        )
        instance_id = new_instance[-1].id
        print(f"An instance named '{instance_name}' with id '{instance_id}' has been created successfully.")

    # Stop the instance
    ec2.Instance(instance_id).stop()
    print(f"An instance named '{instance_name}' with id '{instance_id}' has been stopped.")

    # Start the instance
    ec2.Instance(instance_id).stop()
    print(f"An instance named '{instance_name}' with id '{instance_id}' has been started.")

    # Terminate the instance
    ec2.Instance(instance_id).terminate()
    print(f"An instance named '{instance_name}' with id '{instance_id}' has been terminated.")

if __name__ == "__main__":
    main()