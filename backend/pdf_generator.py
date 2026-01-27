from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
import os

# Setup Jinja2 environment
template_dir = os.path.join(os.path.dirname(__file__), 'templates')
env = Environment(loader=FileSystemLoader(template_dir))

def generate_pdf_from_request(outing_request_data, output_path):
    """
    Generates a PDF for an outing request.

    :param outing_request_data: A dictionary containing all the data for the template.
    :param output_path: The path where the generated PDF will be saved.
    """
    template = env.get_template('pdf_template.html')
    
    # We need to provide the absolute path for the image for WeasyPrint
    signature_path = outing_request_data['parent'].signature_png_path
    if signature_path:
        outing_request_data['parent'].signature_png_path = os.path.abspath(signature_path)

    html_out = template.render(
        request=outing_request_data['request'],
        student=outing_request_data['student'],
        parent=outing_request_data['parent']
    )
    
    # Generate PDF
    HTML(string=html_out).write_pdf(output_path)
    
    return output_path
