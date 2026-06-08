from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Directory(db.Model):
    """目录/文件夹模型 - 支持多级目录"""
    __tablename__ = 'directories'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('directories.id'), nullable=True, default=None)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    # 自关联关系
    children = db.relationship(
        'Directory', backref=db.backref('parent', remote_side=[id]),
        lazy='dynamic', cascade='all, delete-orphan',
        order_by='Directory.sort_order'
    )
    # 笔记关系
    notes = db.relationship(
        'Note', backref='directory', lazy='dynamic',
        cascade='all, delete-orphan'
    )

    def to_dict(self, include_children=True):
        data = {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'sort_order': self.sort_order,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
        if include_children:
            children = Directory.query.filter_by(parent_id=self.id).order_by(Directory.sort_order).all()
            notes = Note.query.filter_by(directory_id=self.id).order_by(Note.updated_at.desc()).all()
            data['children'] = [c.to_dict(include_children=True) for c in children]
            data['notes'] = [n.to_dict(include_content=False) for n in notes]
        return data


class Note(db.Model):
    """笔记模型"""
    __tablename__ = 'notes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=True, default='')
    directory_id = db.Column(db.Integer, db.ForeignKey('directories.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self, include_content=True):
        data = {
            'id': self.id,
            'title': self.title,
            'directory_id': self.directory_id,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
        if include_content:
            data['content'] = self.content
        return data
