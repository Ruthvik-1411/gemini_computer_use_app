"""Module that builds the UI part of the application"""
import time
import json
import html
import gradio as gr

custom_css = """
#scroll-box {
    max-height: 450px;
    overflow-y: auto;
    padding: 10px;
    border: 1px solid #e0e0e0;
    border-radius: 5px;
}
pre {
    background-color: #f4f4f4;
    padding: 10px;
    border-radius: 5px;
    white-space: pre-wrap;
    word-wrap: break-word;
}
"""

auto_scroll_js = """
function autoScroll() {
    const container = document.getElementById('scroll-box');
    if (container) {
        container.scrollTop = container.scrollHeight;
    }
}
"""

def stream_content(goal, url, steps):
    """Simulates Backend api call and responses"""
    print(f"Goal: {goal}")
    print(f"Initial URL: {url}")
    print(f"Maximum Steps: {steps}")
    content_history = ""
    for i in range(steps):
        text_chunk = f"<h3>Processing Step {i+1}</h3><p>Lorem ipsum salt pepper is some text used for filling empty space. Agent generated the following data...</p>"

        json_data = {
            "step": i + 1,
            "status": "Completed",
            "items_processed": (i + 1) * 10,
            "details": {
                "id": f"process_id_00{i+1}",
                "timestamp": time.time()
            }
        }
        
        # format json for pretty printing and escape html chars
        pretty_json = json.dumps(json_data, indent=2)
        escaped_json = html.escape(pretty_json)

        content_history += text_chunk
        content_history += f"<pre><code>{escaped_json}</code></pre><hr>"

        yield content_history
        # simulate latency b/w steps
        time.sleep(0.7)

def process_inputs(goal: str, url: str, steps):
    """Receives the user inputs when the 'Go' button is clicked."""
    print(f"Goal: {goal}")
    print(f"Initial URL: {url}")
    print(f"Maximum Steps: {steps}")
    url = ("https://" + url) if not url.startswith("https://") else url
    return f"**Provided Goal:**\n\n{goal}", url, 0

def start_timer_and_navigate():
    """Activates the timer and navigates to the next step."""
    return gr.Walkthrough(selected=2), gr.Timer(active=True)

def manual_stop_and_navigate(time_value, goal_text, logs_html):
    """
    Stops the timer, formats the final time, navigates to the
    report screen and populates the report.
    """
    final_time = format_display(time_value)
    return gr.Walkthrough(selected=3), gr.Timer(active=False), final_time, goal_text, logs_html

def auto_complete_and_navigate(time_value, goal_text, logs_html):
    """Moves to Step 3, stops timer, and populates the report."""
    final_time = format_display(time_value)
    return gr.Walkthrough(selected=3), gr.Timer(active=False), final_time, goal_text, logs_html

def update_time(current_time):
    """Increment elapsed time by 1 second."""
    return current_time + 1

def format_display(time_value):
    """Convert seconds to mm:ss format."""
    mins, secs = divmod(time_value, 60)
    return f"Time elapsed: `{mins:02d}:{secs:02d}`"

with gr.Blocks() as demo:
    with gr.Walkthrough(selected=1) as walkthrough:
        with gr.Step("Step 1",
                     id=1):
            # Inputs screen
            gr.Markdown("# Gemini Computer Use Application\n" \
            "### Provide a task and initial url to start with and see the automation run effortlessly.")
            goal_input = gr.Textbox(type="text",
                                    placeholder="What's the featured article on wikipedia today.",
                                    autoscroll=True,
                                    lines=4,
                                    interactive=True,
                                    min_width=1000,
                                    show_label=False)
            with gr.Row():
                initial_url_input = gr.Textbox(type="text",
                                               placeholder="https://",
                                               lines=1,
                                               interactive=True,
                                               show_label=False)
                max_steps_input = gr.Slider(minimum=5,
                                            maximum=40,
                                            value=10,
                                            step=5,
                                            show_label=False,
                                            interactive=True)
            start_btn = gr.Button("Go",
                                  min_width="100",
                                  variant="primary")
        with gr.Step("Step 2",
                     id=2):
            # Live updates screen
            gr.Markdown("Processing your request...")
            with gr.Row():
                with gr.Column(scale=1,
                               min_width=300):
                    goal_display = gr.Markdown(
                        "Provided goal will be displayed here.",
                        show_label=False,
                        max_height="10vw",
                        min_height="7vw",
                        padding=True,)
                    html_output = gr.Markdown(
                        value="<p>Agent is processing the request</p>",
                        height="30vw")
                with gr.Column(scale=2,
                               min_width=800):
                    current_url_display = gr.TextArea(
                        value="https://",
                        show_label=False,
                        lines=1)
                    current_img_display = gr.Image(show_label=False)
                    with gr.Row(max_height="1vw"):
                        session_time = gr.State(0)
                        display = gr.Markdown("Time elapsed: `00:00`",
                                              show_label=False)
                        timer = gr.Timer(1.0,
                                         active=False)
                        timer.tick(update_time,
                                   inputs=session_time,
                                   outputs=session_time)
                        session_time.change(format_display,
                                            session_time,
                                            display)
                        stop_btn = gr.Button(value="Stop",
                                             variant="primary",
                                             min_width=100)
        with gr.Step("Step 3", id=3):
            # Final report
            gr.Markdown("# Download Report")
            with gr.Row():
                with gr.Column(scale=1,
                               min_width=300):
                    final_goal_display = gr.Markdown(
                        "Provided goal will be displayed here.",
                        show_label=False,
                        max_height="10vw",
                        min_height="7vw",
                        padding=True
                    )
                    final_html_output = gr.Markdown(
                        value="<p>Agent is processing the request</p>",
                        height="30vw")
                with gr.Column(scale=2, min_width=800):
                    final_url_display = gr.TextArea(
                        value="https://",
                        show_label=False,
                        lines=1)
                    final_img_display = gr.Image(show_label=False)
                    with gr.Row(max_height="1vw"):
                        total_time_display = gr.Markdown(
                            "Time elapsed: `00:00`",
                            show_label=False)
                        download_btn = gr.DownloadButton(
                            value="Download Report",
                            variant="primary",
                            min_width=100)
    start_btn.click(
        fn=process_inputs,
        inputs=[goal_input, initial_url_input, max_steps_input],
        outputs=[goal_display, current_url_display, session_time]
    ).then(
        fn=start_timer_and_navigate,
        outputs=[walkthrough, timer]
    ).then(
        fn=stream_content,
        inputs=[goal_input, initial_url_input, max_steps_input],
        outputs=html_output
    ).then(
        fn=auto_complete_and_navigate,
        inputs=[session_time, goal_display, html_output],
        outputs=[walkthrough, timer, total_time_display, final_goal_display, final_html_output]
    )

    stop_btn.click(
        fn=manual_stop_and_navigate,
        inputs=[session_time, goal_display, html_output],
        outputs=[walkthrough, timer, total_time_display, final_goal_display, final_html_output]
    )

demo.launch(css=custom_css)
