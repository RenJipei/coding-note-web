from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from config import SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS
from models import db, Directory, Note
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
app.config['JSON_AS_ASCII'] = False

CORS(app, supports_credentials=True)
db.init_app(app)

with app.app_context():
    db.create_all()
    # 确保有根目录
    root = Directory.query.filter_by(parent_id=None).first()
    if not root:
        root = Directory(name='根目录', parent_id=None, sort_order=0)
        db.session.add(root)
        db.session.commit()
        print('✅ 根目录创建成功')
    print('✅ 数据表初始化完成')


# ==================== 目录 API ====================

@app.route('/api/directories', methods=['GET'])
def get_directories():
    """获取整个目录树"""
    roots = Directory.query.filter_by(parent_id=None).order_by(Directory.sort_order).all()
    return jsonify({'code': 200, 'data': [r.to_dict() for r in roots]})


@app.route('/api/directories', methods=['POST'])
def create_directory():
    """创建目录"""
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'code': 400, 'msg': '目录名称不能为空'}), 400

    parent_id = data.get('parent_id')
    if parent_id:
        parent = Directory.query.get(parent_id)
        if not parent:
            return jsonify({'code': 400, 'msg': '父目录不存在'}), 400

    # 同级目录下名称不能重复
    existing = Directory.query.filter_by(name=name, parent_id=parent_id).first()
    if existing:
        return jsonify({'code': 400, 'msg': '同级目录下名称不能重复'}), 400

    max_order = Directory.query.filter_by(parent_id=parent_id).count()
    directory = Directory(name=name, parent_id=parent_id, sort_order=max_order)
    db.session.add(directory)
    db.session.commit()
    return jsonify({'code': 200, 'data': directory.to_dict(), 'msg': '创建成功'})


@app.route('/api/directories/<int:dir_id>', methods=['PUT'])
def update_directory(dir_id):
    """更新目录名称"""
    directory = Directory.query.get(dir_id)
    if not directory:
        return jsonify({'code': 404, 'msg': '目录不存在'}), 404

    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'code': 400, 'msg': '目录名称不能为空'}), 400

    # 同级下不能重名
    existing = Directory.query.filter(
        Directory.name == name,
        Directory.parent_id == directory.parent_id,
        Directory.id != dir_id
    ).first()
    if existing:
        return jsonify({'code': 400, 'msg': '同级目录下名称已存在'}), 400

    directory.name = name
    directory.updated_at = datetime.now()
    db.session.commit()
    return jsonify({'code': 200, 'data': directory.to_dict(), 'msg': '更新成功'})


@app.route('/api/directories/<int:dir_id>', methods=['DELETE'])
def delete_directory(dir_id):
    """删除目录（级联删除子目录和笔记）"""
    directory = Directory.query.get(dir_id)
    if not directory:
        return jsonify({'code': 404, 'msg': '目录不存在'}), 404

    db.session.delete(directory)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '删除成功'})


# ==================== 笔记 API ====================

@app.route('/api/notes', methods=['GET'])
def get_notes():
    """获取笔记列表，支持按目录筛选"""
    directory_id = request.args.get('directory_id', type=int)
    query = Note.query

    if directory_id:
        query = query.filter_by(directory_id=directory_id)

    notes = query.order_by(Note.updated_at.desc()).all()
    return jsonify({'code': 200, 'data': [n.to_dict(include_content=False) for n in notes]})


@app.route('/api/notes/<int:note_id>', methods=['GET'])
def get_note(note_id):
    """获取单篇笔记详情"""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'code': 404, 'msg': '笔记不存在'}), 404
    return jsonify({'code': 200, 'data': note.to_dict(include_content=True)})


@app.route('/api/notes', methods=['POST'])
def create_note():
    """创建笔记"""
    data = request.get_json()
    title = data.get('title', '').strip()
    if not title:
        title = '未命名笔记'

    directory_id = data.get('directory_id')
    if not directory_id:
        return jsonify({'code': 400, 'msg': '请选择所属目录'}), 400

    directory = Directory.query.get(directory_id)
    if not directory:
        return jsonify({'code': 400, 'msg': '所属目录不存在'}), 400

    note = Note(title=title, content=data.get('content', ''), directory_id=directory_id)
    db.session.add(note)
    db.session.commit()
    return jsonify({'code': 200, 'data': note.to_dict(), 'msg': '创建成功'})


@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def update_note(note_id):
    """更新笔记"""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'code': 404, 'msg': '笔记不存在'}), 404

    data = request.get_json()
    if 'title' in data and data['title'].strip():
        note.title = data['title'].strip()
    if 'content' in data:
        note.content = data['content']
    note.updated_at = datetime.now()
    db.session.commit()
    return jsonify({'code': 200, 'data': note.to_dict(), 'msg': '保存成功'})


@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    """删除笔记"""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'code': 404, 'msg': '笔记不存在'}), 404

    db.session.delete(note)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '删除成功'})


# ==================== 笔记移动 ====================

@app.route('/api/notes/<int:note_id>/move', methods=['PUT'])
def move_note(note_id):
    """移动笔记到其他目录"""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'code': 404, 'msg': '笔记不存在'}), 404

    data = request.get_json()
    new_directory_id = data.get('directory_id')
    if not new_directory_id:
        return jsonify({'code': 400, 'msg': '请选择目标目录'}), 400

    directory = Directory.query.get(new_directory_id)
    if not directory:
        return jsonify({'code': 400, 'msg': '目标目录不存在'}), 400

    note.directory_id = new_directory_id
    note.updated_at = datetime.now()
    db.session.commit()
    return jsonify({'code': 200, 'msg': '移动成功'})


# ==================== 搜索 API ====================

@app.route('/api/notes/search', methods=['GET'])
def search_notes():
    """搜索笔记（标题和内容）"""
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify({'code': 400, 'msg': '请输入搜索关键词'}), 400

    notes = Note.query.filter(
        db.or_(
            Note.title.like(f'%{keyword}%'),
            Note.content.like(f'%{keyword}%')
        )
    ).order_by(Note.updated_at.desc()).all()

    return jsonify({'code': 200, 'data': [n.to_dict(include_content=False) for n in notes]})


# ==================== 获取完整目录树（含笔记） ====================

@app.route('/api/tree', methods=['GET'])
def get_full_tree():
    """获取完整的目录+笔记树"""
    roots = Directory.query.filter_by(parent_id=None).order_by(Directory.sort_order).all()
    return jsonify({'code': 200, 'data': [r.to_dict() for r in roots]})


# ==================== 前端静态文件 ====================

# 尝试多个可能的 dist 路径
_frontend_dist = None
_possible_paths = [
    os.path.join(os.path.dirname(__file__), '..', 'frontend', 'dist'),
    os.path.join(os.path.dirname(__file__), '..', '..', 'frontend', 'dist'),
    os.path.join(os.path.dirname(__file__), 'dist'),
]
for p in _possible_paths:
    if os.path.isdir(p) and os.path.isfile(os.path.join(p, 'index.html')):
        _frontend_dist = os.path.abspath(p)
        break

if _frontend_dist:
    print(f'[INFO] 前端静态文件目录: {_frontend_dist}')

    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        if not path:
            return send_from_directory(_frontend_dist, 'index.html')
        file_path = os.path.join(_frontend_dist, path)
        if os.path.isfile(file_path):
            return send_from_directory(_frontend_dist, path)
        return send_from_directory(_frontend_dist, 'index.html')
else:
    print('[WARN] 未找到前端 dist 目录，请先构建前端')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
