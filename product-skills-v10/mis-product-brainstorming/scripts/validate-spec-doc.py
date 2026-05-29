import re

def validate_spec_doc(file_path):
    """
    验证需求规格文档是否符合规范
    :param file_path: 文档路径
    :return: 验证结果（通过/不通过+问题列表）
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    issues = []

    # 1. 占位符检查
    placeholder_pattern = r'TBD|TODO|待确定|待办'
    if re.search(placeholder_pattern, content, re.IGNORECASE):
        issues.append("存在未替换的占位符（TBD/TODO/待确定等）")

    # 2. 一致性检查（简易版：检查「痛点」与「方案」是否关联）
    if "核心痛点" in content and "方案设计" in content:
        pain_points = re.findall(r'核心痛点：(.*?)\n', content)
        design_content = re.findall(r'推荐方案：(.*?)\n', content)
        if not any(p in ''.join(design_content) for p in pain_points):
            issues.append("方案设计与核心痛点无关联，存在一致性问题")

    # 3. 范围检查
    if "范围边界" not in content:
        issues.append("未明确需求范围边界，存在蔓延风险")

    # 4. 模糊性检查
    vague_pattern = r'可能|大概|或许|适当|相关'
    if re.search(vague_pattern, content):
        issues.append("存在模糊表述（可能/大概/或许等），需明确")

    if not issues:
        return "验证通过：文档符合自审规范", []
    else:
        return "验证不通过：存在以下问题", issues

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("使用方式：python validate-spec-doc.py <文档路径>")
        sys.exit(1)
    result, issues = validate_spec_doc(sys.argv[1])
    print(result)
    for idx, issue in enumerate(issues, 1):
        print(f"{idx}. {issue}")
