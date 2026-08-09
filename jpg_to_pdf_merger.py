#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JPG → PDF 変換・結合ツール
Apple Silicon (M1/M2/M3) Mac 対応 / Windows・Linuxでも動作します。

必要ライブラリ:
    pip install Pillow

実行方法:
    python3 jpg_to_pdf_merger.py

機能:
    - 複数のJPG画像を選択
    - ドラッグ&ドロップ的な並び替え(リスト内で上下移動)
    - 選択した画像を1つのPDFファイルに結合して保存
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Pillowがインストールされていません。次のコマンドを実行してください:")
    print("    pip3 install Pillow")
    sys.exit(1)


class JpgToPdfApp:
    def __init__(self, root):
        self.root = root
        self.root.title("JPG → PDF 変換・結合ツール")
        self.root.geometry("560x480")
        self.root.minsize(480, 400)

        self.image_paths = []  # 選択された画像のフルパスを順番に保持

        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        # 上部: 操作ボタン
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(fill="x", padx=10)

        tk.Button(top_frame, text="画像を追加", command=self.add_images).pack(
            side="left", padx=4
        )
        tk.Button(top_frame, text="選択を削除", command=self.remove_selected).pack(
            side="left", padx=4
        )
        tk.Button(top_frame, text="全て削除", command=self.clear_all).pack(
            side="left", padx=4
        )
        tk.Button(top_frame, text="上へ", command=self.move_up).pack(
            side="left", padx=4
        )
        tk.Button(top_frame, text="下へ", command=self.move_down).pack(
            side="left", padx=4
        )

        # 中央: リストボックス(選択順 = PDFのページ順)
        list_frame = tk.Frame(self.root)
        list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,
            yscrollcommand=scrollbar.set,
            font=("Menlo", 11),
        )
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        # 下部: 変換ボタン & ステータス
        bottom_frame = tk.Frame(self.root, pady=10)
        bottom_frame.pack(fill="x", padx=10)

        self.status_var = tk.StringVar(value="画像を追加してください")
        tk.Label(bottom_frame, textvariable=self.status_var, anchor="w").pack(
            side="left", fill="x", expand=True
        )

        tk.Button(
            bottom_frame,
            text="PDFに変換して保存",
            command=self.convert_to_pdf,
            bg="#2d6cdf",
            fg="white",
            padx=10,
            pady=4,
        ).pack(side="right")

    # -------------------------------------------------------------- Logic
    def add_images(self):
        try:
            paths = filedialog.askopenfilenames(
                title="JPG画像を選択",
                filetypes=[
                    ("JPEG images", "*.jpg *.jpeg *.JPG *.JPEG"),
                    ("すべてのファイル", "*.*"),
                ],
            )
        except Exception as e:
            messagebox.showerror("エラー", f"ファイル選択でエラーが発生しました:\n{e}")
            return

        if not paths:
            return

        # macOSの一部Tk環境では、タプルではなく1つの文字列(中括弧区切り)で
        # 返ってくることがあるため、その場合はsplitlistで正しく分解する
        if isinstance(paths, str):
            paths = self.root.tk.splitlist(paths)

        added = 0
        for p in paths:
            p = str(p)
            if not os.path.isfile(p):
                continue
            self.image_paths.append(p)
            self.listbox.insert(tk.END, os.path.basename(p))
            added += 1

        if added == 0:
            messagebox.showwarning(
                "警告",
                "画像を追加できませんでした。選択したファイルが見つからないか、"
                "アプリがそのフォルダにアクセスできない可能性があります。\n"
                "(macOSの「システム設定 > プライバシーとセキュリティ > ファイルとフォルダ」で"
                "このアプリのアクセス許可を確認してください)",
            )

        self._update_status()

    def remove_selected(self):
        selected = list(self.listbox.curselection())
        selected.reverse()  # 後ろから削除してインデックスずれを防ぐ
        for idx in selected:
            self.listbox.delete(idx)
            del self.image_paths[idx]
        self._update_status()

    def clear_all(self):
        self.listbox.delete(0, tk.END)
        self.image_paths.clear()
        self._update_status()

    def move_up(self):
        selected = list(self.listbox.curselection())
        for idx in selected:
            if idx == 0:
                continue
            self._swap(idx, idx - 1)
            self.listbox.selection_set(idx - 1)

    def move_down(self):
        selected = list(self.listbox.curselection())
        for idx in reversed(selected):
            if idx == len(self.image_paths) - 1:
                continue
            self._swap(idx, idx + 1)
            self.listbox.selection_set(idx + 1)

    def _swap(self, i, j):
        self.image_paths[i], self.image_paths[j] = (
            self.image_paths[j],
            self.image_paths[i],
        )
        text_i = self.listbox.get(i)
        text_j = self.listbox.get(j)
        self.listbox.delete(min(i, j), max(i, j))
        first, second = (text_j, text_i) if i < j else (text_i, text_j)
        self.listbox.insert(min(i, j), first)
        self.listbox.insert(max(i, j), second)

    def _update_status(self):
        n = len(self.image_paths)
        self.status_var.set(f"{n} 枚の画像が選択されています" if n else "画像を追加してください")

    def convert_to_pdf(self):
        if not self.image_paths:
            messagebox.showwarning("警告", "画像が選択されていません。")
            return

        save_path = filedialog.asksaveasfilename(
            title="PDFを保存",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="merged.pdf",
        )
        if not save_path:
            return

        try:
            images = []
            for p in self.image_paths:
                img = Image.open(p)
                # スマホ等で撮影した写真のEXIF回転情報を反映してから使う
                # (これをしないと、写真によっては向きが90度/180度ずれて
                #  PDF化される)
                img = ImageOps.exif_transpose(img)
                # PDF保存にはRGBモードが必要(CMYK/JPEGのRGBA対策)
                if img.mode != "RGB":
                    img = img.convert("RGB")
                images.append(img)

            first, rest = images[0], images[1:]
            first.save(save_path, save_all=True, append_images=rest)

            self.status_var.set(f"保存しました: {save_path}")
            messagebox.showinfo("完了", f"PDFを保存しました:\n{save_path}")
        except Exception as e:
            messagebox.showerror("エラー", f"変換中にエラーが発生しました:\n{e}")


def main():
    root = tk.Tk()
    # macOS (Apple Silicon含む) での見た目を少し改善
    try:
        style = ttk.Style()
        if "aqua" in style.theme_names():
            style.theme_use("aqua")
    except Exception:
        pass

    app = JpgToPdfApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
