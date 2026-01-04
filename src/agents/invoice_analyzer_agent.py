from src.agents.models import InvoiceModel
from src.agents.prompts import analyze_invoice_prompt_template
from src.config import get_clients
import logging
from datetime import datetime, timezone

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)



async def invoice_analyzer_agent(raw_invoice:str):

    model = get_clients().openai_client

    response = await model.chat.completions.create(
        response_model=InvoiceModel,
        model="gpt-4o-mini",
        messages=[
            {"role" : "user", "content" : analyze_invoice_prompt_template.format(raw_invoice=raw_invoice)}
        ]
    )
    if response.valid:
        response =  response.model_dump()
        dt = datetime.fromisoformat(response['delivery_date']).replace(tzinfo=timezone.utc)
        response['delivery_date'] = dt.isoformat()
        return response
    else:
        logger.error(f"Invalid Invoice : {raw_invoice}")
        return None