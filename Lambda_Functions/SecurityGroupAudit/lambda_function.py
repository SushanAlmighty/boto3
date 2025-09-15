import boto3
import os

def lambda_handler(event, context):
    
    ec2 = boto3.resource('ec2')
    sns = boto3.client('sns')
    sns_topic_arn = os.environ['SNS_TOPIC_ARN_SG']

    security_groups = ec2.security_groups.all()
    for sg in security_groups:
        # print(f"Checking security goup '{sg.id}' ({sg.group_name}).")
        for rule in sg.ip_permissions:
            for ip_range in rule['IpRanges']:
                if ip_range['CidrIp'] == '0.0.0.0/0':
                    message = (f"WARN: Inbound rule in security group '{sg.id}' ({sg.group_name}) allows traffic from any IP address .")
                    sns.publish(TopicArn=sns_topic_arn, Message=message)
    return {
        'statusCode': 200,
        'body': 'Security audit complete'
    }
