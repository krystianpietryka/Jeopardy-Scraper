import scraping, helper_functions
from loggers import logger_error, logger_info, now, script_dir, error_log_filename, execution_log_filename

def main():      
    gdrive_folder_id = '1o-VA_OqQoDDG5gfDzAhWPZyILWgWHfIb'
    try:
        main_url, room_amount_query_parameter_string = scraping.create_main_url(number_of_rooms = [2,3])
        amount_of_pages = scraping.get_amount_of_pages(main_url)
        scraped_urls =  scraping.scrape_urls(pages_to_loop_through = amount_of_pages, room_amount_query_parameter_string = room_amount_query_parameter_string)
        all_data = scraping.scrape_all_urls(scraped_urls)
        dataframe = helper_functions.create_dataframe(all_data)
        excel_directory = script_dir + '/OLX_oferty/'
        excel_filename = 'All_OLX_Oferty_' + now + '.xlsx'
        # excel_absoulute_path = excel_directory + excel_filename
        helper_functions.save_to_excel(dataframe, excel_directory, excel_filename)
        helper_functions.upload_to_google_drive(excel_directory, excel_filename, gdrive_folder_id)
        good_offers_dataframe = helper_functions.get_good_offers(dataframe)
        if len(good_offers_dataframe.columns) == 0 or len(good_offers_dataframe.index) == 0 or good_offers_dataframe.empty:
            pass
        else:
            logger_info.info(f'Good offers Exist')
            good_excel_filename = 'Good_OLX_Oferty_' + now + '.xlsx'
            good_excel_absolute_path = excel_directory + good_excel_filename
            helper_functions.save_to_excel(good_offers_dataframe, excel_directory, good_excel_filename)
            helper_functions.upload_to_google_drive(excel_directory, good_excel_filename, gdrive_folder_id)
            good_offers_html = helper_functions.dataframe_to_html(good_offers_dataframe)
            helper_functions.send_mail(good_offers_html, execution_log_filename, error_log_filename, good_excel_absolute_path)
    except Exception as e:
        logger_error.info(f"{str(e)}")
    finally:
        pass

if __name__ == "__main__":  
    main()

    #TODO
    #przerzucic na 2 typy maili (EXCELLENT i oaky)
    #naprawic hyperlonki w excelu
    #