from main import main
from email_sender import send_email_with_attachment

if __name__ == "__main__":
    out_path = main()
    if out_path:
        send_email_with_attachment(out_path)
    else:
        print("Report generation failed; email not sent.")
