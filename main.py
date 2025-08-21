import streamlit as st
import json

def generate_form_from_template(template, path=""):
    """
    Recursively generates a Streamlit form based on a JSON template,
    with better UI for nested objects and lists.
    """
    user_inputs = {}
    for key, value in template.items():
        # Create a unique key for each widget to avoid conflicts
        widget_key = f"{path}.{key}" if path else key

        if isinstance(value, dict):
            # Use an expander for nested dictionaries to improve layout
            with st.expander(key, expanded=True):
                user_inputs[key] = generate_form_from_template(value, path=widget_key)
        elif isinstance(value, list):
            st.subheader(f"{key} (list)")

            # Initialize the list in session_state if it doesn't exist
            if widget_key not in st.session_state:
                st.session_state[widget_key] = list(value)

            current_list = st.session_state[widget_key]
            
            # Display each item in the list with a remove button
            for i in range(len(current_list)):
                item_path = f"{widget_key}[{i}]"
                cols = st.columns((8, 1))
                with cols[0]:
                    if isinstance(current_list[i], dict):
                        current_list[i] = generate_form_from_template(current_list[i], path=item_path)
                    else:
                        current_list[i] = st.text_input(
                            f"Item {i+1}",
                            value=current_list[i],
                            key=item_path
                        )
                with cols[1]:
                    if st.button("🗑️", key=f"remove_{item_path}", help=f"Remove item {i+1}"):
                        current_list.pop(i)
                        st.experimental_rerun()

            # Button to add a new item to the list
            if st.button(f"Add to {key}", key=f"add_{widget_key}"):
                # Add a new item based on the template's first item, or a default
                if value:
                    new_item = value[0]
                else:
                    new_item = ""  # Default for an empty list
                current_list.append(new_item)
                st.experimental_rerun()
            
            user_inputs[key] = current_list
        else:
            # Handle simple key-value pairs
            user_inputs[key] = st.text_input(f"Enter value for {key}", value=value, key=widget_key)
            
    return user_inputs

def main():
    """
    Main function to run the Streamlit app.
    This application is cross-platform and works on Windows, Linux, and macOS.
    """
    st.title("JSON Config Builder")

    st.sidebar.header("Upload JSON Template")
    uploaded_file = st.sidebar.file_uploader("Upload a JSON file", type="json")

    if uploaded_file is None:
        st.info("Please upload a JSON template file to begin.")
        return

    template_json = uploaded_file.getvalue().decode("utf-8")
    # When a new file is uploaded, clear the session state to avoid conflicts
    if "last_uploaded_filename" not in st.session_state or st.session_state.last_uploaded_filename != uploaded_file.name:
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.session_state.last_uploaded_filename = uploaded_file.name

    try:
        template = json.loads(template_json)
    except json.JSONDecodeError:
        st.error("Invalid JSON template.")
        return

    st.sidebar.header("Current Template")
    st.sidebar.json(template)

    st.header("Fill out the configuration")
    filled_config = generate_form_from_template(template)

    if st.button("Generate Configuration"):
        st.header("Generated JSON Configuration")
        st.json(filled_config)
        # Provide a download button for the generated JSON
        st.download_button(
            label="Download JSON",
            data=json.dumps(filled_config, indent=4),
            file_name="config.json",
            mime="application/json",
        )

if __name__ == "__main__":
    main()
