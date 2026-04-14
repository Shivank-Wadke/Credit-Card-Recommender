import openai
from django.conf import settings

openai.api_type = "azure"
openai.api_base = settings.AZURE_OPENAI_ENDPOINT
openai.api_version = "2024-02-15-preview"
openai.api_key = settings.AZURE_OPENAI_API_KEY

def get_credit_card_recommendation(credit_cards, category,ecommerce_site):
    prompt = f"""
    Given the following credit cards: {credit_cards}, and the category of purchase: {category} from {ecommerce_site} which credit card provides the best benefits? Provide a concise recommendation.Ensure that you give the discount in rupees. Limit the response to 50 words and give a single answer and tell why it is beneficial? Also state the discount amount and cashback.
    """

    try:
        response = openai.ChatCompletion.create(
            engine=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are a helpful credit card recommender."},
                {"role": "user", "content": prompt}
            ],
            #temperature = 1.0,
            #top_p=1.0
            #model=deployment,
            #messages=messages,
            temperature=1,  
            top_p=1,  
            frequency_penalty=0,  
            presence_penalty=0,
            stop=None,  
            stream=False
        )
        return response["choices"][0]["message"]["content"]

    except openai.error.OpenAIError as e:
        return f"Azure OpenAI Error: {str(e)}"
