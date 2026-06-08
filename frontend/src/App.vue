<template>
  <div id="app">
    <!-- 顶部导航 -->
    <div class="top-bar">
      <div class="top-bar-left">
        <i class="el-icon-notebook-2 logo-icon"></i>
        <span class="logo-text">CodingNote</span>
      </div>
      <div class="top-bar-center">
        <el-autocomplete
          v-model="searchKeyword"
          :fetch-suggestions="handleSearch"
          placeholder="搜索笔记..."
          prefix-icon="el-icon-search"
          size="small"
          clearable
          @select="handleSearchSelect"
          style="width: 320px"
        >
          <template slot-scope="{ item }">
            <div class="search-item">
              <i class="el-icon-document"></i>
              <span>{{ item.title }}</span>
              <span class="search-dir">{{ item.dir_name }}</span>
            </div>
          </template>
        </el-autocomplete>
      </div>
    </div>

    <div class="main-container">
      <!-- 左侧目录树 -->
      <div class="sidebar">
        <div class="sidebar-header">
          <span>目录</span>
          <el-button type="text" size="mini" @click="showCreateDirDialog()" icon="el-icon-folder-add">新建目录</el-button>
        </div>
        <div class="sidebar-tree">
          <el-tree
            ref="tree"
            :data="treeData"
            :props="treeProps"
            node-key="id"
            default-expand-all
            highlight-current
            @node-click="handleNodeClick"
            :expand-on-click-node="false"
          >
            <span class="custom-tree-node" slot-scope="{ node, data }">
              <span v-if="data.notes !== undefined" class="tree-label" :title="data.name || '未命名笔记'">
                <i class="el-icon-folder" v-if="!data.is_note"></i>
                <i class="el-icon-document" v-else></i>
                <span>{{ data.name || '未命名笔记' }}</span>
              </span>
              <span v-else class="tree-label" :title="data.name || '未命名笔记'">
                <i class="el-icon-document"></i>
                <span>{{ data.name || '未命名笔记' }}</span>
              </span>
              <span class="tree-actions" v-if="data.notes !== undefined" @click.stop>
                <el-button type="text" size="mini" icon="el-icon-plus" @click="showCreateNoteDialog(data)" title="新建笔记"></el-button>
                <el-button type="text" size="mini" icon="el-icon-edit" @click="showEditDirDialog(data)" title="重命名"></el-button>
                <el-button type="text" size="mini" icon="el-icon-folder-add" @click="showCreateDirDialog(data)" title="新建子目录"></el-button>
                <el-button type="text" size="mini" icon="el-icon-delete" @click="handleDeleteDir(data)" style="color:#e6a23c" title="删除"></el-button>
              </span>
              <span class="tree-actions" v-else @click.stop>
                <el-button type="text" size="mini" icon="el-icon-edit" @click="showEditNoteTitleDialog(data)" title="重命名"></el-button>
                <el-button type="text" size="mini" icon="el-icon-delete" @click="handleDeleteNote(data)" style="color:#e6a23c" title="删除"></el-button>
              </span>
            </span>
          </el-tree>
        </div>
      </div>

      <!-- 右侧编辑器区域 -->
      <div class="editor-area" v-loading="editorLoading">
        <!-- 没有选中笔记时的空状态 -->
        <div class="editor-empty" v-if="!currentNote">
          <i class="el-icon-notebook-2"></i>
          <p>选择左侧目录或笔记开始编辑</p>
        </div>

        <!-- 预览模式 -->
        <template v-if="currentNote && previewMode">
          <div class="note-header">
            <div class="note-title-row">
              <span class="preview-title">{{ currentNote.title }}</span>
              <span class="header-actions">
                <el-button size="mini" type="primary" plain icon="el-icon-edit" @click="enterEditMode">编辑</el-button>
                <el-tag size="small" type="info" effect="plain" v-if="saveStatus">{{ saveStatus }}</el-tag>
              </span>
            </div>
          </div>
          <div class="preview-wrapper">
            <div class="preview-content" v-html="renderedContent"></div>
          </div>
        </template>

        <!-- 编辑模式 -->
        <template v-if="currentNote && !previewMode">
          <div class="note-header">
            <div class="note-title-row">
              <el-input
                v-model="currentNote.title"
                size="small"
                class="note-title-input"
                placeholder="输入笔记标题..."
              ></el-input>
              <span class="header-actions">
                <el-button size="mini" @click="cancelEdit">取消</el-button>
                <el-button size="mini" type="primary" @click="saveAndPreview" :loading="saveLoading">保存</el-button>
              </span>
            </div>
          </div>
          <div class="editor-wrapper">
            <vue-editor
              ref="vueEditor"
              :key="'editor-' + currentNote.id"
              v-model="currentNote.content"
              :editor-toolbar="toolbar"
              use-custom-image-handler
              @text-change="onContentChange"
              @init="handleEditorInit"
            ></vue-editor>
          </div>
        </template>
      </div>
    </div>

    <!-- 创建/编辑目录对话框 -->
    <el-dialog :title="dirDialogTitle" :visible.sync="dirDialogVisible" width="360px" :close-on-click-modal="false">
      <el-form label-position="top">
        <el-form-item label="目录名称">
          <el-input v-model="dirForm.name" placeholder="请输入目录名称" maxlength="50" @keyup.enter.native="submitDir"></el-input>
        </el-form-item>
      </el-form>
      <span slot="footer">
        <el-button @click="dirDialogVisible = false" size="small">取消</el-button>
        <el-button type="primary" @click="submitDir" size="small">确定</el-button>
      </span>
    </el-dialog>

    <!-- 新建笔记对话框 -->
    <el-dialog title="新建笔记" :visible.sync="noteDialogVisible" width="360px" :close-on-click-modal="false">
      <el-form label-position="top">
        <el-form-item label="所属目录">
          <el-cascader
            v-model="noteForm.directoryPath"
            :options="cascaderOptions"
            :props="cascaderProps"
            placeholder="请选择目录"
            style="width: 100%"
            clearable
          ></el-cascader>
        </el-form-item>
        <el-form-item label="笔记标题">
          <el-input v-model="noteForm.title" placeholder="笔记标题（可选）" maxlength="100" @keyup.enter.native="submitNote"></el-input>
        </el-form-item>
      </el-form>
      <span slot="footer">
        <el-button @click="noteDialogVisible = false" size="small">取消</el-button>
        <el-button type="primary" @click="submitNote" size="small">创建</el-button>
      </span>
    </el-dialog>

    <!-- 插入表格对话框 -->
    <el-dialog title="插入表格" :visible.sync="tableDialogVisible" width="360px" :close-on-click-modal="false">
      <el-form label-position="top" inline>
        <el-form-item label="行数" style="width:48%">
          <el-input-number v-model="tableRows" :min="1" :max="20" size="small" style="width:100%"></el-input-number>
        </el-form-item>
        <el-form-item label="列数" style="width:48%">
          <el-input-number v-model="tableCols" :min="1" :max="20" size="small" style="width:100%"></el-input-number>
        </el-form-item>
      </el-form>
      <span slot="footer">
        <el-button @click="tableDialogVisible = false" size="small">取消</el-button>
        <el-button type="primary" @click="insertTable" size="small">插入</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
import { VueEditor } from 'vue2-editor'
import 'vue2-editor/dist/vue2-editor.css'
import {
  getTree, createDirectory, updateDirectory, deleteDirectory,
  getNote, createNote, updateNote, deleteNote, searchNotes
} from './api/index'

/**
 * 安全复制文本到剪贴板（兼容非HTTPS环境）
 * @param {string} text - 要复制的文本
 * @returns {Promise<void>}
 */
function copyToClipboard(text) {
  // 优先使用 Clipboard API（需要 HTTPS 或 localhost）
  if (typeof navigator.clipboard !== 'undefined' && navigator.clipboard) {
    return navigator.clipboard.writeText(text)
  }
  // 降级方案：创建临时 textarea
  return new Promise((resolve, reject) => {
    try {
      const textarea = document.createElement('textarea')
      textarea.value = text
      textarea.style.position = 'fixed'
      textarea.style.left = '-9999px'
      document.body.appendChild(textarea)
      textarea.select()
      document.execCommand('copy')
      document.body.removeChild(textarea)
      resolve()
    } catch (err) {
      reject(err)
    }
  })
}

export default {
  name: 'App',
  components: { VueEditor },
  data() {
    return {
      // 目录树
      treeData: [],
      treeProps: { children: 'children', label: 'name' },

      // 当前笔记
      currentNote: null,
      editorLoading: false,
      previewMode: true,
      saveLoading: false,
      editBackup: null,
      saveStatus: '',
      saveTimer: null,

      // 搜索
      searchKeyword: '',

      // 目录对话框
      dirDialogVisible: false,
      dirDialogTitle: '新建目录',
      dirForm: { name: '', parentId: null, editId: null },

      // 笔记对话框
      noteDialogVisible: false,
      noteForm: { directoryPath: [], title: '' },
      cascaderOptions: [],
      cascaderProps: {
        value: 'id',
        label: 'name',
        children: 'children',
        checkStrictly: true
      },

      // 编辑器配置
      toolbar: [
        [{ header: [1, 2, 3, false] }],
        ['bold', 'italic', 'underline', 'strike'],
        [{ color: [] }, { background: [] }],
        [{ list: 'ordered' }, { list: 'bullet' }, { list: 'check' }],
        [{ indent: '-1' }, { indent: '+1' }],
        ['blockquote', 'code-block'],
        ['table'],  // 自定义表格按钮
        [{ align: [] }],
        ['link', 'image'],
        ['clean']
      ],
      contentChanged: false,

      // 插入表格对话框
      tableDialogVisible: false,
      tableRows: 3,
      tableCols: 4
    }
  },
  computed: {
    /** 预览模式渲染的HTML内容 */
    renderedContent() {
      if (!this.currentNote || !this.currentNote.content) return '<p style="color:#c0c4cc">暂无内容</p>'
      return this.currentNote.content
    }
  },
  mounted() {
    this.loadTree()
    // 全局Ctrl+S快捷键
    document.addEventListener('keydown', this.handleKeydown)
    // 组件销毁时移除事件
    this.$once('hook:beforeDestroy', () => {
      document.removeEventListener('keydown', this.handleKeydown)
    })
  },
  methods: {
    // ========== 数据加载 ==========
    async loadTree() {
      try {
        const res = await getTree()
        if (res.data.code === 200) {
          this.treeData = this.transformTree(res.data.data)
        }
      } catch (e) {
        this.$message.error('加载目录树失败')
      }
    },

    /** 将后端返回的树数据中的 notes 合并为 children 节点，用于 el-tree 渲染 */
    transformTree(nodes) {
      return nodes.map(node => {
        // 递归处理子目录
        if (node.children && node.children.length > 0) {
          node.children = this.transformTree(node.children)
        }
        // 将笔记转为树节点，追加到 children
        if (node.notes && node.notes.length > 0) {
          const noteNodes = node.notes.map(note => ({
            id: 'note-' + note.id,          // 加前缀避免与目录id冲突
            name: note.title || '未命名笔记',
            noteId: note.id,                 // 保存真实笔记id
            is_note: true
          }))
          if (!node.children) node.children = []
          node.children = node.children.concat(noteNodes)
        }
        // 保留 notes 属性供模板 v-if 判断是否为目录
        return node
      })
    },

    // ========== 目录操作 ==========
    handleNodeClick(data) {
      if (data.is_note) {
        // 点击的是笔记
        this.openNote(data)
      }
    },

    async openNote(data, editMode) {
      this.editorLoading = true
      const noteId = data.noteId || data.id
      try {
        const res = await getNote(noteId)
        if (res.data.code === 200 && res.data.data) {
          this.currentNote = res.data.data
          this.contentChanged = false
          this.previewMode = !editMode
          if (this.previewMode) {
            // 预览模式：等待DOM更新后给代码块添加复制按钮
            this.$nextTick(() => {
              setTimeout(() => this.attachCopyButtons(), 200)
            })
          }
        } else {
          this.currentNote = null
        }
      } catch (e) {
        this.$message.error('加载笔记失败')
        this.currentNote = null
      }
      this.editorLoading = false
    },

    // ========== 预览/编辑模式切换 ==========
    /** 进入编辑模式（备份当前内容用于取消时恢复） */
    enterEditMode() {
      this.editBackup = {
        title: this.currentNote.title,
        content: this.currentNote.content
      }
      this.previewMode = false
    },

    /** 取消编辑，恢复到进入编辑前的状态 */
    cancelEdit() {
      if (this.editBackup) {
        this.currentNote.title = this.editBackup.title
        this.currentNote.content = this.editBackup.content
      }
      this.contentChanged = false
      this.previewMode = true
      this.$nextTick(() => {
        setTimeout(() => this.attachCopyButtons(), 200)
      })
    },

    /** 保存并切回预览模式 */
    async saveAndPreview() {
      if (!this.currentNote || !this.currentNote.id) return
      this.saveLoading = true
      try {
        await updateNote(this.currentNote.id, {
          title: this.currentNote.title,
          content: this.currentNote.content
        })
        this.contentChanged = false
        this.saveStatus = '已保存'
        this.previewMode = true
        this.$message.success('保存成功')
        // 刷新树（标题可能变了）
        this.loadTree()
        this.$nextTick(() => {
          setTimeout(() => this.attachCopyButtons(), 200)
        })
        setTimeout(() => { this.saveStatus = '' }, 2000)
      } catch (e) {
        this.$message.error('保存失败')
      }
      this.saveLoading = false
    },

    // ========== 表格支持 ==========
    /** 编辑器初始化完成回调 - 注册自定义表格按钮 + 表格粘贴兼容 */
    handleEditorInit(editor) {
      // 注册自定义表格按钮
      const toolbar = editor.getModule('toolbar')
      if (toolbar) {
        toolbar.addHandler('table', () => {
          this.tableDialogVisible = true
        })
      }
      // 拦截粘贴事件：如果粘贴内容包含 <table>，直接用原始 HTML 插入保留表格
      const root = editor.root
      root.addEventListener('paste', (e) => {
        // 延迟执行，等待 Quill 默认粘贴行为完成
        setTimeout(() => {
          // 检查编辑器内容中是否包含表格标签但被 Quill 剥离了
          const html = e.clipboardData?.getData('text/html')
          if (html && /<table/i.test(html)) {
            // Quill 可能已经剥离了表格，重新用 dangerouslyPasteHTML 替换
            const selection = editor.getSelection()
            if (selection) {
              // 获取当前范围内的文本内容判断是否有表格被剥离
              const delta = editor.getContents(selection.index, selection.length || 1)
              const text = delta.ops ? delta.ops.map(o => o.insert || '').join('') : ''
              // 如果粘贴后只有纯文本（表格被剥离了），重新插入HTML
              if (text && !/<table/i.test(editor.root.innerHTML)) {
                editor.clipboard.dangerouslyPasteHTML(selection.index, html, 'user')
              }
            }
          }
        }, 10)
      })
    },

    /** 在编辑器中插入 HTML 表格 */
    insertTable() {
      const rows = this.tableRows || 3
      const cols = this.tableCols || 4
      let html = '<table style="border-collapse:collapse;width:100%"><tbody>'
      for (let r = 0; r < rows; r++) {
        html += '<tr>'
        for (let c = 0; c < cols; c++) {
          html += `<td style="border:1px solid #ccc;padding:6px 10px;min-width:60px">&nbsp;</td>`
        }
        html += '</tr>'
      }
      html += '</tbody></table><br>'
      // 使用 Clipboard API 嵌入 HTML
      const quill = this.$refs.vueEditor?.quill
      if (quill) {
        const range = quill.getSelection(true)
        quill.clipboard.dangerouslyPasteHTML(range.index, html)
      }
      this.tableDialogVisible = false
      this.contentChanged = true
    },

    showCreateDirDialog(parent) {
      this.dirDialogTitle = '新建目录'
      this.dirForm = { name: '', parentId: parent ? parent.id : null, editId: null }
      this.dirDialogVisible = true
    },

    showEditDirDialog(data) {
      this.dirDialogTitle = '重命名目录'
      this.dirForm = { name: data.name, parentId: data.parent_id, editId: data.id }
      this.dirDialogVisible = true
    },

    async submitDir() {
      if (!this.dirForm.name.trim()) {
        this.$message.warning('请输入目录名称')
        return
      }
      try {
        if (this.dirForm.editId) {
          await updateDirectory(this.dirForm.editId, { name: this.dirForm.name })
          this.$message.success('重命名成功')
        } else {
          await createDirectory({ name: this.dirForm.name, parent_id: this.dirForm.parentId })
          this.$message.success('创建成功')
        }
        this.dirDialogVisible = false
        await this.loadTree()
      } catch (e) {
        this.$message.error('操作失败')
      }
    },

    handleDeleteDir(data) {
      if (data.notes) {
        // 是目录才可删除
        this.$confirm(`确定删除目录"${data.name}"及其所有子目录和笔记吗？`, '确认删除', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }).then(async () => {
          try {
            await deleteDirectory(data.id)
            this.$message.success('删除成功')
            if (this.currentNote) {
              const dirIds = this.getDirIds(this.treeData)
              if (!dirIds.includes(this.currentNote.directory_id)) {
                this.currentNote = null
              }
            }
            await this.loadTree()
          } catch (e) {
            this.$message.error('删除失败')
          }
        }).catch(() => {})
      }
    },

    getDirIds(tree) {
      let ids = []
      for (const node of tree) {
        if (!node.is_note) {
          ids.push(node.id)
        }
        if (node.children) ids = ids.concat(this.getDirIds(node.children))
      }
      return ids
    },

    // ========== 笔记操作 ==========
    showCreateNoteDialog(dirData) {
      // 构建级联选择器选项
      this.cascaderOptions = this.buildCascaderOptions(this.treeData)
      // 设置默认选中的目录
      const path = this.findNodePath(this.treeData, dirData.id)
      this.noteForm = { directoryPath: path, title: '' }
      this.noteDialogVisible = true
    },

    buildCascaderOptions(tree) {
      return tree.map(node => {
        // 过滤掉笔记节点，只保留目录
        if (node.notes === undefined) return null
        const option = { id: node.id, name: node.name, value: node.id, label: node.name }
        if (node.children && node.children.length > 0) {
          const children = this.buildCascaderOptions(node.children).filter(Boolean)
          if (children.length > 0) option.children = children
        }
        return option
      }).filter(Boolean)
    },

    findNodePath(tree, targetId, currentPath = []) {
      for (const node of tree) {
        if (node.notes === undefined) continue
        const newPath = [...currentPath, node.id]
        if (node.id === targetId) return newPath
        if (node.children) {
          const found = this.findNodePath(node.children, targetId, newPath)
          if (found) return found
        }
      }
      return currentPath
    },

    async submitNote() {
      const dirId = this.noteForm.directoryPath[this.noteForm.directoryPath.length - 1]
      if (!dirId) {
        this.$message.warning('请选择所属目录')
        return
      }
      try {
        const res = await createNote({
          title: this.noteForm.title || '未命名笔记',
          directory_id: dirId,
          content: ''
        })
        this.$message.success('笔记创建成功')
        this.noteDialogVisible = false
        await this.loadTree()
        // 自动打开新笔记并进入编辑模式
        this.openNote(res.data.data, true)
      } catch (e) {
        this.$message.error('创建笔记失败')
      }
    },

    showEditNoteTitleDialog(data) {
      const noteId = data.noteId || data.id
      this.$prompt('输入新标题', '重命名笔记', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputValue: data.name
      }).then(async ({ value }) => {
        if (value && value.trim()) {
          try {
            await updateNote(noteId, { title: value.trim() })
            this.$message.success('重命名成功')
            if (this.currentNote && this.currentNote.id === noteId) {
              this.currentNote.title = value.trim()
            }
            await this.loadTree()
          } catch (e) {
            this.$message.error('重命名失败')
          }
        }
      }).catch(() => {})
    },

    handleDeleteNote(data) {
      const noteId = data.noteId || data.id
      this.$confirm(`确定删除笔记"${data.name || data.title}"吗？`, '确认删除', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await deleteNote(noteId)
          this.$message.success('删除成功')
          if (this.currentNote && this.currentNote.id === noteId) {
            this.currentNote = null
          }
          await this.loadTree()
        } catch (e) {
          this.$message.error('删除失败')
        }
      }).catch(() => {})
    },

    // ========== 编辑模式 ==========
    onContentChange() {
      this.contentChanged = true
    },

    async autoSave() {
      if (!this.currentNote || !this.currentNote.id) return
      // 如果有待执行的定时器，清除它
      if (this.saveTimer) {
        clearTimeout(this.saveTimer)
        this.saveTimer = null
      }
      if (!this.contentChanged) return
      try {
        this.saveStatus = '保存中...'
        await updateNote(this.currentNote.id, {
          title: this.currentNote.title,
          content: this.currentNote.content
        })
        this.contentChanged = false
        this.saveStatus = '已保存'
        setTimeout(() => { this.saveStatus = '' }, 2000)
      } catch (e) {
        this.saveStatus = '保存失败'
        setTimeout(() => { this.saveStatus = '' }, 3000)
      }
    },

    handleKeydown(e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault()
        if (this.currentNote && !this.previewMode) {
          this.saveAndPreview()
        }
      }
    },

    // ========== 预览代码块复制按钮 ==========
    /** 给预览模式中所有代码块添加右上角复制按钮 */
    attachCopyButtons() {
      // 仅在预览模式下执行
      if (!this.previewMode) return

      const container = document.querySelector('.preview-content')
      if (!container) {
        setTimeout(() => this.attachCopyButtons(), 300)
        return
      }

      let addedCount = 0
      container.querySelectorAll('pre').forEach(pre => {
        if (pre.querySelector('.code-copy-btn')) return
        if (getComputedStyle(pre).position === 'static') {
          pre.style.position = 'relative'
        }

        const btn = document.createElement('button')
        btn.className = 'code-copy-btn'
        btn.textContent = '复制'
        btn.addEventListener('click', (e) => {
          e.stopPropagation()
          // 深克隆pre，移除复制按钮，再取textContent，避免包含按钮文字
          const clone = pre.cloneNode(true)
          const btnInClone = clone.querySelector('.code-copy-btn')
          if (btnInClone) btnInClone.remove()
          const code = clone.textContent || ''
          copyToClipboard(code).then(() => {
            btn.textContent = '已复制'
            setTimeout(() => { btn.textContent = '复制' }, 1500)
          }).catch(() => {
            btn.textContent = '复制失败'
            setTimeout(() => { btn.textContent = '复制' }, 2000)
          })
        })
        pre.appendChild(btn)
        addedCount++
      })

      if (addedCount === 0 && container.textContent.trim().length > 0) {
        setTimeout(() => this.attachCopyButtons(), 500)
      }
    },

    // ========== 搜索 ==========
    async handleSearch(query, cb) {
      if (!query.trim()) {
        cb([])
        return
      }
      try {
        const res = await searchNotes(query)
        if (res.data.code === 200) {
          // 给搜索结果增加 dir_name
          const results = res.data.data.map(n => ({
            ...n,
            value: n.title,
            dir_name: ''
          }))
          cb(results)
        }
      } catch (e) {
        cb([])
      }
    },

    handleSearchSelect(item) {
      this.openNote(item)
      this.searchKeyword = ''
    }
  }
}
</script>

<style>
/* 全局样式 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: #f5f5f5;
  color: #333;
  height: 100vh;
  overflow: hidden;
}
#app {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

/* 顶部栏 */
.top-bar {
  height: 48px;
  background: #fff;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  align-items: center;
  padding: 0 20px;
  flex-shrink: 0;
  z-index: 10;
}
.top-bar-left {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 160px;
}
.logo-icon {
  font-size: 22px;
  color: #409EFF;
}
.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}
.top-bar-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

/* 主体区域 */
.main-container {
  display: flex;
  flex: 1;
  overflow: hidden;
}

/* 侧边栏 */
.sidebar {
  width: 280px;
  background: #fff;
  border-right: 1px solid #e8e8e8;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}
.sidebar-header {
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #f0f0f0;
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}
.sidebar-tree {
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
}

/* 自定义树节点 */
.custom-tree-node {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
  padding-right: 8px;
  overflow: hidden;
}
.tree-label {
  display: flex;
  align-items: center;
  gap: 4px;
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.tree-label i {
  font-size: 14px;
  color: #909399;
  flex-shrink: 0;
}
.tree-label .el-icon-folder {
  color: #e6a23c;
}
.tree-label span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.tree-actions {
  display: inline-flex;
  gap: 2px;
  flex-shrink: 0;
  margin-left: 4px;
}
.tree-actions .el-button--mini {
  padding: 3px 4px;
  font-size: 11px;
}
.tree-actions .el-button--mini [class*=el-icon-] {
  font-size: 11px;
}
.el-tree-node__content {
  height: 34px !important;
  padding: 0 8px !important;
}
.el-tree-node__content:hover {
  background: #f0f7ff !important;
}
.el-tree--highlight-current .el-tree-node.is-current > .el-tree-node__content {
  background: #ecf5ff !important;
}

/* 编辑器区域 */
.editor-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  overflow: hidden;
}
.note-header {
  padding: 12px 24px 0;
  border-bottom: 1px solid #f0f0f0;
}
.note-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 12px;
}
.note-title-input .el-input__inner {
  border: none;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  height: 40px;
  padding: 0;
}
.note-title-input .el-input__inner:focus {
  box-shadow: none;
}
.save-status {
  flex-shrink: 0;
  font-size: 12px;
}

/* 编辑器内容区 */
.editor-wrapper {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px 24px;
}
.editor-wrapper .quill-editor {
  height: calc(100vh - 160px);
  display: flex;
  flex-direction: column;
}
.editor-wrapper .ql-container {
  flex: 1;
  overflow-y: auto;
  font-size: 15px;
  line-height: 1.7;
}
.editor-wrapper .ql-editor {
  min-height: 300px;
}
.editor-wrapper .ql-editor table {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0;
}
.editor-wrapper .ql-editor td,
.editor-wrapper .ql-editor th {
  border: 1px solid #d0d5dd;
  padding: 6px 10px;
  min-width: 50px;
}
.editor-wrapper .ql-editor th {
  background: #f8f9fa;
  font-weight: 600;
}
.editor-wrapper .ql-editor pre.ql-syntax {
  background: #f6f8fa;
  color: #24292e;
  border-radius: 6px;
  padding: 14px 16px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 13px;
  line-height: 1.6;
  overflow-x: auto;
  border: 1px solid #e8e8e8;
  position: relative;
}

/* 代码块右上角复制按钮 - 默认可见，hover加深 */
.code-copy-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  z-index: 2;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #d0d5dd;
  border-radius: 4px;
  padding: 3px 10px;
  font-size: 12px;
  color: #667085;
  cursor: pointer;
  line-height: 1.6;
  transition: all 0.2s ease;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
.code-copy-btn:hover {
  background: #fff;
  border-color: #409EFF;
  color: #409EFF;
  box-shadow: 0 1px 4px rgba(64,158,255,0.2);
}
.editor-wrapper .ql-toolbar {
  border: 1px solid #e8e8e8;
  border-radius: 6px 6px 0 0;
  background: #fafafa;
  position: sticky;
  top: 0;
  z-index: 5;
}
.editor-wrapper .ql-container {
  border: 1px solid #e8e8e8;
  border-top: none;
  border-radius: 0 0 6px 6px;
}

/* 预览模式 */
.preview-wrapper {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px 24px;
}
.preview-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  line-height: 36px;
}
.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.preview-content {
  font-size: 15px;
  line-height: 1.8;
  color: #333;
}
.preview-content h1 { font-size: 22px; margin: 20px 0 12px; font-weight: 600; }
.preview-content h2 { font-size: 19px; margin: 18px 0 10px; font-weight: 600; }
.preview-content h3 { font-size: 17px; margin: 16px 0 8px; font-weight: 600; }
.preview-content p { margin: 8px 0; }
.preview-content ul, .preview-content ol { padding-left: 24px; margin: 8px 0; }
.preview-content li { margin: 4px 0; }
.preview-content blockquote {
  border-left: 3px solid #409EFF;
  padding: 8px 16px;
  margin: 12px 0;
  background: #f8f9fa;
  color: #666;
  border-radius: 0 4px 4px 0;
}
.preview-content pre {
  background: #f6f8fa;
  color: #24292e;
  border-radius: 6px;
  padding: 14px 16px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 13px;
  line-height: 1.6;
  overflow-x: auto;
  border: 1px solid #e8e8e8;
  position: relative;
  margin: 12px 0;
}
.preview-content code {
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 13px;
  color: #d63384;
}
.preview-content pre code {
  background: none;
  padding: 0;
  color: inherit;
  font-size: inherit;
}
.preview-content img { max-width: 100%; border-radius: 4px; }
.preview-content table {
  border-collapse: collapse;
  width: 100%;
  margin: 12px 0;
}
.preview-content th, .preview-content td {
  border: 1px solid #e0e0e0;
  padding: 8px 12px;
  text-align: left;
}
.preview-content th {
  background: #f8f9fa;
  font-weight: 600;
}

/* 空状态 */
.editor-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}
.editor-empty i {
  font-size: 64px;
  margin-bottom: 16px;
}
.editor-empty p {
  font-size: 15px;
  margin-bottom: 8px;
}
.editor-empty .sub {
  font-size: 13px;
  color: #dcdfe6;
}

/* 搜索 */
.search-item {
  display: flex;
  align-items: center;
  gap: 6px;
}
.search-item i {
  color: #909399;
}
.search-dir {
  font-size: 12px;
  color: #c0c4cc;
  margin-left: auto;
}

/* 滚动条 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #d0d0d0;
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background: #b0b0b0;
}

/* Element UI 覆盖 */
.el-dialog__body {
  padding: 20px 20px 0;
}
.el-tree-node__expand-icon {
  font-size: 12px !important;
}
</style>
