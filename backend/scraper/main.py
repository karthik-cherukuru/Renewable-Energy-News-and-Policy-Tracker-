import json
import os
import boto3
import uuid
from datetime import datetime

s3 = boto3.client('s3')
RAW_BUCKET = os.environ.get('RAW_BUCKET')

def lambda_handler(event, context):
    print("Starting policy scraper...")
    
    # In a real scenario, this would use requests/BeautifulSoup to scrape sites.
    # We are generating mock data to demonstrate the Translate/Comprehend pipeline.
    
    mock_articles = [
        {
            "id": str(uuid.uuid4()),
            "source": "Ministry of New and Renewable Energy, India",
            "url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2000000",
            "title": "New Green Hydrogen Subsidy Framework Announced",
            "content": "The Government of India has announced a Rs. 200 crore subsidy scheme for green hydrogen project developers. The scheme aims to reduce the cost of production by 20% over the next 5 years.",
            "language": "en",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "Bundesnetzagentur, Germany",
            "url": "https://www.bundesnetzagentur.de/EN/Areas/Energy/Companies/SecurityOfSupply/start.html",
            "title": "Neue Netzanschlussregeln für Offshore-Windparks",
            "content": "Die Bundesnetzagentur hat neue Regeln für den Netzanschluss von Offshore-Windparks veröffentlicht, wodurch Projektfristen verkürzt und Planungsprozesse beschleunigt werden.",
            "language": "de",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "Ministerio para la Transición Ecológica, Spain",
            "url": "https://www.miteco.gob.es/en/energia/temas/energias-renovables/",
            "title": "Actualización de las normativas de energía solar fotovoltaica",
            "content": "El Ministerio ha actualizado las normativas que afectan a instalaciones solares fotovoltaicas de gran escala, introduciendo nuevos requisitos ambientales.",
            "language": "es",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "Reuters Energy & Climate",
            "url": "https://www.reuters.com/sustainability/climate-energy/",
            "title": "UK Grid Reforms to Accelerate Clean Energy Projects",
            "content": "The UK has introduced reforms to prioritize ready-to-build renewable energy projects and eliminate delays caused by inactive proposals, unlocking significant investment opportunities.",
            "language": "en",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "European Commission Energy",
            "url": "https://energy.ec.europa.eu/news/commission-assesses-eu-countries-security-oil-and-gas-supply-conflict-middle-east-continues-2026-04-30_en",
            "title": "EU Renewable Energy Policy Updates",
            "content": "The European Commission continues to strengthen renewable energy targets and regulatory frameworks under the Green Deal to accelerate energy transition across member states.",
            "language": "en",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "U.S. Department of Energy",
            "url": "https://www.energy.gov/eere/renewable-energy",
            "title": "Advancements in U.S. Renewable Energy Programs",
            "content": "The DOE outlines new funding programs and tax incentives aimed at boosting solar, wind, and hydrogen project deployment across the United States.",
            "language": "en",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "Ofgem, United Kingdom",
            "url": "https://www.ofgem.gov.uk/news/understand-your-energy-costs-if-you-are-not-protected-energy-price-cap",
            "title": "Energy Market Reforms to Support Net Zero",
            "content": "Ofgem is implementing regulatory changes to improve grid efficiency and support faster integration of renewable energy projects into the national system.",
            "language": "en",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "Australian Energy Regulator",
            "url": "https://www.aer.gov.au/news/articles/communications/aer-approves-cost-pass-through-applications-ausnet-services-jemena-cpu-evoenergy-and-energex",
            "title": "Grid Integration Standards for Renewables",
            "content": "Australia has updated its grid integration standards to improve stability and support higher penetration of renewable energy sources.",
            "language": "en",
            "published_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "source": "National Development and Reform Commission, China",
            "url": "https://www.ndrc.gov.cn/fzggw/wld/lichunlin/zyhd/202604/t20260428_1404924.html",
            "title": "可再生能源发展政策更新",
            "content": "中国国家发展改革委发布新的可再生能源发展政策，强调风电和太阳能项目的扩展以及财政支持措施。",
            "language": "zh",
            "published_at": datetime.utcnow().isoformat()
        }
    ]
    
    for article in mock_articles:
        file_key = f"incoming/{article['id']}.json"
        
        s3.put_object(
            Bucket=RAW_BUCKET,
            Key=file_key,
            Body=json.dumps(article),
            ContentType='application/json'
        )
        print(f"Uploaded {file_key} to {RAW_BUCKET}")

    return {
        'statusCode': 200,
        'body': json.dumps(f'Successfully scraped and uploaded {len(mock_articles)} articles.')
    }
