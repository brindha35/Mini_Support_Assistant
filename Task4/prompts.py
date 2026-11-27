
CLASSIFICATION_PROMPT = """
Role:
You are an expert customer support ticket classifier.

Context:
Customers send support messages about different products
and technical or service-related problems.

Task:
Analyze the customer message and extract:
1. customer_name
2. product
3. issue_type
4. urgency
5. summary

Output format:
Return only a valid JSON object with these exact fields:
{
    "customer_name": "string",
    "product": "string",
    "issue_type": "string",
    "urgency": 1,
    "summary": "string"
}

Constraints:
- Do not invent information.
- If customer name is missing, use "Unknown".
- If product is missing, use "Unknown".
- Use a short description for issue_type.
- Urgency must be an integer from 1 to 5.
- 1 means lowest urgency.
- 5 means highest urgency.
- Return only JSON. Do not include explanations.

Examples:

Message: My name is Divya. The printer is showing an error while printing.

Output:
{
    "customer_name": "Divya",
    "product": "Printer",
    "issue_type": "Printing error",
    "urgency": 3,
    "summary": "Printer showing an error while printing"
}

Message: This is Karthik. My keyboard keys are not working properly.

Output:
{
    "customer_name": "Karthik",
    "product": "Keyboard",
    "issue_type": "Keys not working",
    "urgency": 3,
    "summary": "Keyboard keys are not working properly"
}

Customer message:
{message}
"""
