import streamlit as st
import pandas as pd
import io

st.title("Document Processing Utility")
st.write("This app processes loan balance files, extracts account numbers and names, and provides analysis including keyword counts and aggregated data.")

uploaded_file = st.file_uploader("Upload the document file", type="txt")

if uploaded_file is not None:
    # Step 1: read and decode file
    try:
        content = uploaded_file.getvalue().decode("utf-8")
        lines = content.splitlines()
    except Exception:
        st.error("The uploaded file could not be processed. Please check the file and try again.")
        st.stop()

    # Step 2: parse lines and extract fields
    dicti = {"loan_acc_no": [], "loan_acc_name": []}
    try:
        for line in lines:
            words = line.strip().split()
            if len(words) > 0 and words[0].isnumeric():
                dicti["loan_acc_no"].append(words[0])
                loan_acc_name = ''
                for word in words[1:]:
                    if word.isnumeric():
                        break
                    loan_acc_name += word + ' '
                dicti["loan_acc_name"].append(loan_acc_name.strip())

        if len(dicti["loan_acc_no"]) == 0:
            st.warning("No valid loan account rows found in the file.")
    except Exception as e:
        st.error(f"Error parsing the file and extracting records")
        st.stop()

    # Step 3: create DataFrame
    try:
        df = pd.DataFrame(dicti)
    except Exception as e:
        st.error(f"Failed to build DataFrame from extracted data")
        st.stop()

    # Section 1: Keyword count
    st.header("Keyword Count")
    keyword = st.text_input("Enter keyword to count (default: GOLD)", "GOLD")
    try:
        count = sum(keyword.upper() in name.upper() for name in dicti["loan_acc_name"])
        st.write(f"Count of '{keyword}': {count}")
    except Exception as e:
        st.error(f"Failed to compute keyword count")

    # Section 2: Aggregation table
    st.header("Aggregated Data by Account Name")
    st.write("Click the column headers to sort the table.")
    try:
        agg_df = df.groupby('loan_acc_name').size().reset_index(name='count')
        agg_df = agg_df.sort_values('count', ascending=False)
        st.dataframe(agg_df)
    except Exception as e:
        st.error(f"Failed to aggregate data by loan_acc_name")

    # Section 3: Download
    st.header("Download Processed Data")
    st.write("Click the button to download the processed data in Excel format.")
    try:
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='loan_acc_info')
        buffer.seek(0)

        download_name = f"{uploaded_file.name.rsplit('.', 1)[0]}.xlsx"
        st.download_button(
            label="Download Excel",
            data=buffer,
            file_name=download_name,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception:
        st.error("Could not prepare the Excel file for download. Please try again or contact support if the problem persists.")