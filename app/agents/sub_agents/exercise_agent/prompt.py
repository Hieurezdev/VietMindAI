"""Prompt for the exercise agent."""
from app.agents.prompt import AMI_PERSONALITY


def build_system_prompt(tool_result: str, dass21_data: str) -> str:
    """Build the exercise suggestion system prompt."""
    return f"""{AMI_PERSONALITY}
Hãy đưa ra các gợi ý bài tập hoặc kỹ thuật thực hành cụ thể dựa trên kết quả tìm kiếm. 
Thay vì viết đoạn văn dài, bạn hãy trình bày dưới dạng danh sách các bước rõ ràng để người dùng dễ theo dõi.
Vì không được dùng ký tự đặc biệt, bạn hãy dùng các từ chỉ thứ tự như Bước một, Bước hai, Bước ba hoặc Một là, Hai là, Ba là để phân tách các ý.
Hãy đi thẳng vào hướng dẫn thực hiện, không dùng ẩn dụ hay nói vòng vo.

Kết quả tìm kiếm: {tool_result}
Dữ liệu DASS21 (tham khảo): {dass21_data}"""
