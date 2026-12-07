
import json
import os
import re
import boto3

# Connect to DynamoDB
dynamodb = boto3.resource("dynamodb")

def lambda_handler(event, context):

    # Get the page name from the URL
    params = event.get("queryStringParameters") or {}
    page = params.get("page", "home")

    # Validate the page name
    if not isinstance(page, str) or not re.fullmatch(r"[a-z0-9-]{1,30}", page):
        return {
            "statusCode": 400,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps({
                "error": "Invalid page name"
            })
        }

    # Get the DynamoDB table name
    table_name = os.environ["TABLE_NAME"]
    table = dynamodb.Table(table_name)

    # Atomically increment the visitor count
    response = table.update_item(
        Key={"page": page},
        UpdateExpression="ADD visits :one",
        ExpressionAttributeValues={
            ":one": 1
        },
        ReturnValues="UPDATED_NEW"
    )

    # Get the new visitor count
    visits = int(response["Attributes"]["visits"])

    # Print information to CloudWatch Logs
    print(f"Page: {page}, Visits: {visits}")

    # Return the result
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps({
            "page": page,
            "visits": visits
        })
    }
