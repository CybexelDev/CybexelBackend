
import base64
import logging
import os
import html

import requests
from admin_panel.validators import MAX_RESUME_SIZE
from django.conf import settings


logger = logging.getLogger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


# =====================================================
# COMMON HTML EMAIL TEMPLATE
# =====================================================

def create_email_template(title, subtitle, content):

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>
            @media only screen and (max-width: 600px) {{

                .email-wrapper {{
                    width: 100% !important;
                    padding: 10px !important;
                }}

                .email-card {{
                    width: 100% !important;
                }}

                .content-padding {{
                    padding: 22px 16px !important;
                }}

                .header-padding {{
                    padding: 28px 18px !important;
                }}

                .detail-label {{
                    width: 100% !important;
                    display: block !important;
                    padding-bottom: 4px !important;
                }}

                .detail-value {{
                    display: block !important;
                    padding-top: 0 !important;
                }}

                .email-title {{
                    font-size: 23px !important;
                }}
            }}
        </style>
    </head>

    <body style="
        margin: 0;
        padding: 0;
        background-color: #f1f4f9;
        font-family: Arial, Helvetica, sans-serif;
        color: #243047;
    ">

        <table width="100%" cellpadding="0" cellspacing="0"
            border="0" style="background-color: #f1f4f9;">

            <tr>
                <td align="center" style="padding: 30px 12px;">

                    <table class="email-wrapper email-card"
                        width="620"
                        cellpadding="0"
                        cellspacing="0"
                        border="0"
                        style="
                            max-width: 620px;
                            width: 100%;
                            background-color: #ffffff;
                            border-radius: 12px;
                            overflow: hidden;
                            border: 1px solid #e1e7f0;
                        ">

                        <!-- HEADER -->

                        <tr>
                            <td class="header-padding"
                                align="center"
                                style="
                                    background-color: #102747;
                                    padding: 38px 25px;
                                ">

                                <h1 style="
                                    margin: 0;
                                    color: #ffffff;
                                    font-size: 27px;
                                    font-weight: 700;
                                    letter-spacing: 1px;
                                ">
                                    CYBEXEL
                                </h1>

                                <p style="
                                    color: #b9d2f5;
                                    font-size: 12px;
                                    letter-spacing: 2px;
                                    margin: 9px 0 0;
                                ">
                                    TECHNOLOGIES
                                </p>

                                <div style="
                                    width: 45px;
                                    height: 3px;
                                    background-color: #4d9aff;
                                    margin: 20px auto 0;
                                "></div>

                            </td>
                        </tr>

                        <!-- TITLE -->

                        <tr>
                            <td class="content-padding"
                                style="padding: 32px 35px 15px;">

                                <h2 class="email-title" style="
                                    margin: 0;
                                    color: #102747;
                                    font-size: 26px;
                                    font-weight: 700;
                                ">
                                    {title}
                                </h2>

                                <p style="
                                    margin: 12px 0 0;
                                    color: #718096;
                                    font-size: 14px;
                                    line-height: 1.7;
                                ">
                                    {subtitle}
                                </p>

                            </td>
                        </tr>

                        <!-- MAIN CONTENT -->

                        <tr>
                            <td class="content-padding"
                                style="padding: 20px 35px 35px;">

                                {content}

                            </td>
                        </tr>

                        <!-- FOOTER -->

                        <tr>
                            <td align="center"
                                style="
                                    background-color: #102747;
                                    padding: 25px 20px;
                                ">

                                <p style="
                                    margin: 0;
                                    color: #ffffff;
                                    font-size: 14px;
                                    font-weight: bold;
                                ">
                                    Cybexel Technologies
                                </p>

                                <p style="
                                    margin: 9px 0 0;
                                    color: #b9c9df;
                                    font-size: 12px;
                                    line-height: 1.6;
                                ">
                                    This is an automated notification email.
                                    Please do not reply directly to this email.
                                </p>

                                <p style="
                                    margin: 14px 0 0;
                                    color: #8fa8c8;
                                    font-size: 11px;
                                ">
                                    &copy; Cybexel Technologies. All rights reserved.
                                </p>

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>

        </table>

    </body>
    </html>
    """


# =====================================================
# DETAIL ROW TEMPLATE
# =====================================================

def create_detail_row(label, value):

    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value or "Not provided"))

    return f"""
    <tr>
        <td class="detail-label" width="30%"
            style="
                padding: 14px 12px;
                border-bottom: 1px solid #e9edf3;
                color: #718096;
                font-size: 13px;
                font-weight: bold;
                vertical-align: top;
            ">
            {safe_label}
        </td>

        <td class="detail-value"
            style="
                padding: 14px 12px;
                border-bottom: 1px solid #e9edf3;
                color: #243047;
                font-size: 14px;
                line-height: 1.6;
                vertical-align: top;
                word-break: break-word;
            ">
            {safe_value}
        </td>
    </tr>
    """


# =====================================================
# BREVO EMAIL SENDER
# =====================================================

def send_brevo_email(
    subject,
    message,
    html_content,
    reply_to=None,
    attachment=None
):

    try:

        payload = {
            "sender": {
                "name": settings.BREVO_SENDER_NAME,
                "email": settings.BREVO_SENDER_EMAIL
            },

            "to": [
                {
                    "email": settings.ADMIN_NOTIFICATION_EMAIL
                }
            ],

            "subject": subject,
            "textContent": message,
            "htmlContent": html_content
        }

        if reply_to:
            payload["replyTo"] = {
                "email": reply_to
            }

        if attachment:
            payload["attachment"] = [attachment]

        headers = {
            "accept": "application/json",
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json"
        }

        response = requests.post(
            BREVO_API_URL,
            json=payload,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        logger.info(
            "Brevo email sent successfully: %s",
            subject
        )

        return True

    except requests.RequestException:
        logger.exception("Brevo email sending failed.")
        return False

    except Exception:
        logger.exception("Unexpected Brevo email error.")
        return False


# =====================================================
# CONTACT NOTIFICATION EMAIL
# =====================================================

def send_contact_notification(contact):

    subject = "New Contact Form Submission - Cybexel"

    rows = ""

    rows += create_detail_row(
        "Name",
        getattr(contact, "name", "")
    )

    rows += create_detail_row(
        "Email Address",
        getattr(contact, "email", "")
    )

    rows += create_detail_row(
        "Subject",
        getattr(contact, "subject", "")
    )

    rows += create_detail_row(
        "Message",
        getattr(contact, "message", "")
    )

    content = f"""
    <div style="
        background-color: #f5f8fc;
        border-left: 4px solid #2678d8;
        padding: 16px 18px;
        margin-bottom: 24px;
        border-radius: 5px;
    ">

        <p style="
            margin: 0;
            color: #102747;
            font-size: 14px;
            font-weight: bold;
        ">
            New Enquiry Received
        </p>

        <p style="
            margin: 7px 0 0;
            color: #718096;
            font-size: 13px;
            line-height: 1.6;
        ">
            Someone has submitted a new enquiry through
            your website contact form.
        </p>

    </div>

    <h3 style="
        color: #102747;
        font-size: 16px;
        margin: 0 0 12px;
    ">
        Contact Information
    </h3>

    <table width="100%" cellpadding="0" cellspacing="0"
        style="
            border: 1px solid #e9edf3;
            border-radius: 7px;
            border-collapse: collapse;
        ">

        {rows}

    </table>

    <p style="
        margin-top: 25px;
        color: #718096;
        font-size: 13px;
        line-height: 1.7;
    ">
        Please review this enquiry and contact the
        sender if further information is required.
    </p>
    """

    html_content = create_email_template(
        title="New Contact Enquiry",
        subtitle="A new enquiry has been received from your website.",
        content=content
    )

    text_message = f"""
New Contact Form Submission

Name: {getattr(contact, 'name', '')}
Email: {getattr(contact, 'email', '')}
Subject: {getattr(contact, 'subject', '')}
Message: {getattr(contact, 'message', '')}
"""

    return send_brevo_email(
        subject=subject,
        message=text_message,
        html_content=html_content,
        reply_to=contact.email if contact.email else None
    )


# =====================================================
# CANDIDATE PROFILE NOTIFICATION EMAIL
# =====================================================

def send_candidate_notification(candidate):

    subject = "New Candidate Profile Received - Cybexel"

    rows = ""

    rows += create_detail_row(
        "Candidate Name",
        candidate.name
    )

    rows += create_detail_row(
        "Email Address",
        candidate.email
    )

    rows += create_detail_row(
        "Phone Number",
        candidate.phone
    )

    rows += create_detail_row(
        "Location",
        candidate.location
    )

    attachment = None

    try:

        # Read existing resume without deleting it
        # if candidate.resume:

        #     candidate.resume.open("rb")

        #     try:

        #         resume_data = candidate.resume.read()

        #         filename = os.path.basename(
        #             candidate.resume.name
        #         )

        #         attachment = {
        #             "name": filename,
        #             "content": base64.b64encode(
        #                 resume_data
        #             ).decode("utf-8")
        #         }

        #     finally:
        #         candidate.resume.close()

        if candidate.resume:

            candidate.resume.open("rb")

            try:

                # Read the already-compressed resume
                resume_data = candidate.resume.read()

                # Check maximum resume size (120 KB)
                resume_size = len(resume_data)

                if resume_size > MAX_RESUME_SIZE:

                    logger.error(
                        "Resume exceeds 120 KB. Actual size: %s bytes",
                        resume_size
                    )

                    return False

                filename = os.path.basename(
                    candidate.resume.name
                )

                # Attach compressed resume to Brevo email
                attachment = {
                    "name": filename,
                    "content": base64.b64encode(
                        resume_data
                    ).decode("utf-8")
                }

            finally:
                candidate.resume.close()

        resume_section = """
        <div style="
            background-color: #edf5ff;
            border: 1px solid #cbdff7;
            border-radius: 7px;
            padding: 18px;
            margin-top: 24px;
        ">

            <p style="
                margin: 0;
                color: #102747;
                font-size: 14px;
                font-weight: bold;
            ">
                Resume Attached
            </p>

            <p style="
                margin: 8px 0 0;
                color: #536780;
                font-size: 13px;
                line-height: 1.6;
            ">
                The candidate's resume is attached to this email.
                Please download the attachment to review the profile.
            </p>

        </div>
        """ if attachment else """
        <div style="
            background-color: #fff7e8;
            border: 1px solid #f5d9a5;
            border-radius: 7px;
            padding: 18px;
            margin-top: 24px;
        ">
            <p style="
                margin: 0;
                color: #805b19;
                font-size: 13px;
            ">
                No resume was attached to this submission.
            </p>
        </div>
        """

        content = f"""
        <div style="
            background-color: #f5f8fc;
            border-left: 4px solid #2678d8;
            padding: 16px 18px;
            margin-bottom: 24px;
            border-radius: 5px;
        ">

            <p style="
                margin: 0;
                color: #102747;
                font-size: 14px;
                font-weight: bold;
            ">
                New Candidate Application
            </p>

            <p style="
                margin: 7px 0 0;
                color: #718096;
                font-size: 13px;
                line-height: 1.6;
            ">
                A candidate has submitted their profile
                through your careers website.
            </p>

        </div>

        <h3 style="
            color: #102747;
            font-size: 16px;
            margin: 0 0 12px;
        ">
            Candidate Information
        </h3>

        <table width="100%" cellpadding="0" cellspacing="0"
            style="
                border: 1px solid #e9edf3;
                border-collapse: collapse;
            ">

            {rows}

        </table>

        {resume_section}

        <p style="
            margin-top: 25px;
            color: #718096;
            font-size: 13px;
            line-height: 1.7;
        ">
            Please review the candidate's details and resume
            for further evaluation.
        </p>
        """

        html_content = create_email_template(
            title="New Candidate Application",
            subtitle="A new candidate profile has been submitted.",
            content=content
        )

        text_message = f"""
New Candidate Profile Received

Name: {candidate.name}
Email: {candidate.email}
Phone: {candidate.phone}
Location: {candidate.location}

Resume: {"Attached" if attachment else "Not provided"}
"""

        return send_brevo_email(
            subject=subject,
            message=text_message,
            html_content=html_content,
            reply_to=candidate.email if candidate.email else None,
            attachment=attachment
        )

    except Exception:
        logger.exception(
            "Failed to prepare candidate notification email."
        )
        return False
