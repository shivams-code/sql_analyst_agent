import os
import sys
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_pick import pick_llm
from utils.etl_tools import ETLTools
from models.schema import ETLAgentSchema
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from langchain.tools import tool


@tool
def extract_load_tool(url:str, output_folder:str, format:str) -> str:
    """
    This tool extracts the data from the API (url) and loads it into the
    the desired location (output_folder).

    Args:
        url (str): The API endpoint from which to extract data.
        output_folder (str): The folder where the extracted data will be saved.
        format (str): The format in which to save the extracted data (csv, json, parquet).
    
    Returns:
        str: A message indicating the success or failure of the operation.

    """
    etl_tools = ETLTools()
    return etl_tools.extract_load(url, output_folder, format)


@tool
def transform_load_tool(input_file_path:str,output_folder:str,output_format:str, user_question:str) -> str:
    """
    This tool transforms the data from the specified file and loads it into the
    desired location (output_folder).

    Args:
        input_file_path (str): The path to the file containing the data to be transformed.
        output_folder (str): The folder where the transformed data will be saved.
        output_format (str): The format in which to save the transformed data (csv, json, parquet).
    
    Returns:
        str: A message indicating the success or failure of the operation.

    """
    etl_tools = ETLTools()

    top_3_rows = etl_tools.transform_load_context(input_file_path)

    llm = pick_llm("high")

    prompt = f"""
                You are a data transformation assistant.

                The user wants to transform a dataset.

                Here are the first 3 rows of the dataset:
                {top_3_rows}

                User request:
                {user_question}

                Generate a JSON object containing the required transformations.

                You are allowed to use ONLY these operations:

                1. filter
                - column: column name
                - condition: "eq" or "contains"
                - value: value to compare against

                2. select
                - columns: list of column names to keep

                3. sort
                - column: column name
                - ascending: true or false

                4. dropna
                - columns: list of columns to check for missing values

                Rules:
                - Return ONLY valid JSON.
                - Do not include Markdown code fences.
                - Do not generate Python code.
                - Do not use any operation outside the allowed list.
                - Use the exact column names from the dataset.
                - If no transformation is required, return an empty operations list.

                Required JSON format:
                {{
                    "operations": [
                        {{
                            "type": "filter",
                            "column": "column_name",
                            "condition": "eq",
                            "value": "value"
                        }}
                    ]
                }}
                """

    response = llm.invoke(prompt).content

    try:
        transformations = json.loads(response)

        results = etl_tools.execute_transformations(
            file_path=input_file_path,
            operations=transformations["operations"],
            output_folder=output_folder,
            output_format=output_format
        )

        return results

    except json.JSONDecodeError:
        return "Error: LLM returned invalid JSON."


# Toolkit 
tools = [extract_load_tool, transform_load_tool]
llm = pick_llm("high")
llm_bind = llm.bind_tools(tools)



def llm_node(state: ETLAgentSchema):

    messages = state.messages

    prompt = f"""
        You are a Python Data Analyst who performs ETL operations using tools.

        You have access to these tools:
        1. extract_load_tool
        2. transform_load_tool

        Carefully understand the user's request and select the appropriate tool.

        IMPORTANT RULES FOR transform_load_tool:

        - input_file_path MUST be the original source file that the user wants to
          transform.
        - NEVER use the output_folder or output file as input_file_path.
        - If the user mentions users.csv, use users.csv as the source file.
        - If the user provides a full file path, use that exact path.
        - output_folder must be the destination folder where transformed data
          should be saved.
        - output_format must be the requested output format.
        - user_question must contain the actual transformation instructions.
        - Do not invent an input file path.
        - Do not ask the user for the file location if they have already
          provided it.

        If the operation is performed successfully, inform the user and end
        the conversation.

        Here's the chat history:
        {messages}
    """

    final_answer = llm_bind.invoke(prompt)

    state.messages = messages + [final_answer]

    return state



def tool_node(state:ETLAgentSchema):
    """
    This node is responsible for invoking the appropriate tool based on the user's question and the context provided by the LLM.
    """

    tools_results = []

    tools_by_name = {tool.name: tool for tool in tools}

    tool_calls = state.messages[-1].tool_calls

    for tool_call in tool_calls:

        tool = tools_by_name[tool_call['name']]
        observation = tool.invoke(tool_call['args'])

        tools_results.append(ToolMessage(content=observation, tool_call_id = tool_call['id']))

    state.messages = state.messages + tools_results

    return state   



# Nodes & Edges
etl_analyst_graph = StateGraph(ETLAgentSchema)
etl_analyst_graph.add_node("llm_node", llm_node)
etl_analyst_graph.add_node("tool_node", tool_node)

etl_analyst_graph.add_edge(START, "llm_node")

def is_tool_call(state:ETLAgentSchema):
    tool_calls = state.messages[-1].tool_calls

    if tool_calls:
        return "tool_node"
    else:
        return "end"

etl_analyst_graph.add_conditional_edges(
    "llm_node",is_tool_call,
    {
        "tool_node": "tool_node",
        "end": END
    }
)

etl_analyst_graph.add_edge("tool_node", "llm_node")

etl_analyst = etl_analyst_graph.compile()

if __name__ == "__main__":
    # Compile the Graph
    

    # Optional
    from IPython.display import display, Image
    img = Image(etl_analyst.get_graph().draw_mermaid_png())
    with open("etl_analyst_graph.png", "wb") as f:
        f.write(img.data)


    # response = etl_analyst.invoke(
    #     {"messages":[HumanMessage(content="I want to extract the data from the API endpoint 'https://pokeapi.co/api/v2/pokemon' and save it to data/extract folder in the csv format")]}
    # )


    response = etl_analyst.invoke(
         {"messages":[HumanMessage(content=f"""
            I want to transform the data stored in the 'D:\\PROJECTS\\SQL_ANALYST_AGENT\\data\\extract\\extracted data.csv' file 
            and save the transformed data in the 'D:\\PROJECTS\\SQL_ANALYST_AGENT\\data\\transform' folder in the csv format.
            The transformation should filter the data to show bulbasaur pokemon only.
            """)]}
    )  

    print(response)