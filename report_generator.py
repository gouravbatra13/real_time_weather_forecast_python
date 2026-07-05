from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet

def generate_report(filename, data):

    doc = SimpleDocTemplate(filename)

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "Weather Search Report",
            styles['Title']
        )
    )

    content.append(Spacer(1, 20))

    for row in data:

        report_text = f"""
        <b>Record ID:</b> {row[0]}<br/>
        <b>City:</b> {row[1]}<br/>
        <b>Temperature:</b> {row[2]} °C<br/>
        <b>Humidity:</b> {row[3]} %<br/>
        <b>Wind Speed:</b> {row[4]} m/s<br/>
        <b>Weather Condition:</b> {row[5]}<br/>
        <b>Search Time:</b> {row[6]}<br/>
        """

        content.append(
            Paragraph(
                report_text,
                styles['BodyText']
            )
        )

        content.append(
            Spacer(1, 15)
        )

    doc.build(content)