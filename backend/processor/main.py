import json
import os
import boto3
from urllib.parse import unquote_plus
import time

s3 = boto3.client('s3')
translate = boto3.client('translate')
comprehend = boto3.client('comprehend')
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

PROCESSED_BUCKET = os.environ.get('PROCESSED_BUCKET')
TABLE_NAME = os.environ.get('TABLE_NAME')
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')

def lambda_handler(event, context):
    print("Received event: " + json.dumps(event, indent=2))
    
    table = dynamodb.Table(TABLE_NAME)
    
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = unquote_plus(record['s3']['object']['key'])
        
        print(f"Processing s3://{bucket}/{key}")
        
        try:
            # 1. Get raw document
            response = s3.get_object(Bucket=bucket, Key=key)
            article_data = json.loads(response['Body'].read().decode('utf-8'))
            
            content = article_data.get('content', '')
            original_language = article_data.get('language', 'en')
            
            # 2. Translate if not English
            text_to_analyze = content
            translated_title = article_data['title']
            translated = False
            
            if original_language != 'en':
                print(f"Translating from {original_language} to en...")
                # Translate content
                translation_response = translate.translate_text(
                    Text=content,
                    SourceLanguageCode=original_language,
                    TargetLanguageCode='en'
                )
                text_to_analyze = translation_response['TranslatedText']
                
                # Translate title
                title_translation = translate.translate_text(
                    Text=article_data['title'],
                    SourceLanguageCode=original_language,
                    TargetLanguageCode='en'
                )
                translated_title = title_translation['TranslatedText']
                translated = True
            
            # 3. Comprehend - Extract Entities
            print("Extracting entities with Comprehend...")
            entities_response = comprehend.detect_entities(
                Text=text_to_analyze,
                LanguageCode='en'
            )
            
            entities = [
                entity['Text'] for entity in entities_response['Entities'] 
                if entity['Type'] in ['ORGANIZATION', 'LOCATION', 'COMMERCIAL_ITEM']
            ]
            
            # Extract key phrases
            phrases_response = comprehend.detect_key_phrases(
                Text=text_to_analyze,
                LanguageCode='en'
            )
            
            key_phrases = [phrase['Text'] for phrase in phrases_response['KeyPhrases']]
            
            # 5. Determine Country
            country = "Global"
            source_lower = article_data.get('source', '').lower()
            url_lower = article_data.get('url', '').lower()
            
            if "india" in source_lower or "india" in text_to_analyze.lower() or "mnre.gov.in" in url_lower: 
                country = "India"
            elif "germany" in source_lower or "bundesnetzagentur" in url_lower or "germany" in text_to_analyze.lower(): 
                country = "Germany"
            elif "spain" in source_lower or "miteco.gob.es" in url_lower or "spain" in text_to_analyze.lower(): 
                country = "Spain"
            
            # 4. Prepare processed payload
            processed_data = {
                'id': article_data['id'],
                'source': article_data['source'],
                'url': article_data['url'],
                'title': article_data['title'],
                'translated_title': translated_title,
                'original_content': content,
                'english_content': text_to_analyze,
                'translated': translated,
                'original_language': original_language,
                'published_at': article_data['published_at'],
                'processed_at': time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                'entities': entities,
                'key_phrases': key_phrases,
                'country': country
            }
            
            print(f"Saving to DynamoDB for country: {country}")
            table.put_item(
                Item={
                    'country': country,
                    'timestamp': processed_data['published_at'],
                    'document_id': processed_data['id'],
                    'data': json.dumps(processed_data)
                }
            )
            
            # 6. Save to Processed S3 (for Athena/Glue)
            processed_key = f"processed/{country}/{processed_data['id']}.json"
            s3.put_object(
                Bucket=PROCESSED_BUCKET,
                Key=processed_key,
                Body=json.dumps(processed_data),
                ContentType='application/json'
            )
            
            # 7. Send SNS Alert
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"New Policy Alert: {country}",
                Message=f"A new renewable energy policy has been detected for {country}.\n\nTitle: {processed_data['title']}\n\nSummary/Content:\n{text_to_analyze}\n\nEntities Detected: {', '.join(entities[:5])}\n\nLink: {processed_data['url']}"
            )
            print("Alert sent via SNS")
            
        except Exception as e:
            print(f"Error processing object {key} from bucket {bucket}. Event: {json.dumps(event, indent=2)}")
            print(e)
            raise e
            
    return {
        'statusCode': 200,
        'body': json.dumps('Processing complete')
    }
