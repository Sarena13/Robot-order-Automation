from mss import ScreenShotError
from robocorp.tasks import task
from RPA.Browser.Selenium import Selenium 
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from robocorp import browser
from RPA.PDF import PDF
from RPA.Browser import Browser
from RPA.Archive import Archive
import os 

@task
def order_robots_from_RobortSpareBin():
   """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """ 
   
def open_robot_order_website():
 browser = Selenium()
 browser.open_browser("https://robotsparebinindustries.com/#/robot-order")

def get_orders():
  http = HTTP()
  http.download("https://robotsparebinindustries.com/orders.csv", overwrite=True)

  tables = Tables()
  order_table = tables.read_table_from_csv("orders.csv")
  return order_table

orders = get_orders()

for order in orders:
  print(order)

def close_annoying_modal():
   browser.click_button("ok")

def fill_the_form(order):
  browser.select_from_list_by_value("head", order["Head"])
  browser.click_element(f"id-body-{order['Body']}")
  browser.input_text("xpath://input[@placeholder='Enter the part number for legs']", order["Legs"])
  browser.input_text("id:address", order["Address"]) 

def preview_robot():
  browser.click_button("preview")

def submit_order():
  while True:
    browser.click_button("order")

    if not browser.does_page_contain_element("div.alert-danger"):
      break

  def store_receipt_as_pdf(order_number):
    pdf = PDF()
    output_dir = os.path.join("output", "receipts")
    os.makedirs(output_dir, exist_ok = True)

    file_path = os.path.join(output_dir, f"receipt_{order_number}.pdf")
    receipt_html = browser.get_element_attribute("id:receipt", "outerHTML")
    pdf.html_to_pdf(receipt_html, file_path)

    return file_path 

def screenshot_robot(order_number):
  output_dir = os.path.join("output", "screenshots")
  os.makedirs(output_dir, exist_ok = True)
  screenshot_path = os.path.join(output_dir, f"robot_{order_number}.png")
  browser.screenshot("id:robot-preview-image", screenshot_path)

  return screenshot_path

def embed_screenshot_to_receipt( screenshot, pdf_file):
    pdf = PDF()
    pdf.add_files_to_pdf(
      files=[pdf_file, screenshot],
      target_document=pdf_file,
      append = True
    )

def archive_receipts():
  archive = Archive()

  receipts_folder = "output/receipts"
  zip_file = "output/receipts.zip"

  archive.archive_folder_with_zip(receipts_folder, zip_file, recursive = True)
  return zip_file