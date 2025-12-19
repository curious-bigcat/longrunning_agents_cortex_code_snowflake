import json
import requests
from snowflake.connector import connect

def test_cortex_analyst():
    conn = connect(connection_name='default')
    
    token = conn.rest.token
    host = conn.host
    
    url = f'https://{host}/api/v2/cortex/analyst/message'
    headers = {
        'Authorization': f'Snowflake Token="{token}"',
        'Content-Type': 'application/json'
    }
    
    test_questions = [
        "How many active customers do we have?",
        "What is the average customer lifetime value by segment?",
        "How many customers are at risk of churning?"
    ]
    
    print("=" * 80)
    print("Testing Cortex Analyst with CUSTOMER_360 Semantic Model")
    print("=" * 80)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\nTest {i}: {question}")
        print("-" * 80)
        
        payload = {
            'messages': [
                {
                    'role': 'user',
                    'content': [
                        {
                            'type': 'text',
                            'text': question
                        }
                    ]
                }
            ],
            'semantic_model_file': '@RETAIL360_GOLD.ANALYTICS.SEMANTIC_MODELS/customer_360_semantic_model.yaml'
        }
        
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            message = result.get('message', {})
            content = message.get('content', [])
            
            for item in content:
                if item.get('type') == 'text':
                    print(f"Response: {item.get('text')}")
                elif item.get('type') == 'sql':
                    print(f"\nGenerated SQL:")
                    print(item.get('statement'))
            print("\n✓ Success!")
        else:
            print(f"✗ Error (Status {response.status_code}):")
            print(response.text)
    
    conn.close()
    print("\n" + "=" * 80)
    print("Cortex Analyst testing complete!")
    print("=" * 80)

if __name__ == "__main__":
    test_cortex_analyst()
