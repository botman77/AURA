
"use client";

import React, { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import axios from "axios";
import { FaFileExcel, FaTrash, FaUpload, FaEye, FaRedo } from "react-icons/fa";
import { FiUploadCloud } from "react-icons/fi";
import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";
import * as XLSX from "xlsx";

interface FileWithProgress {
  file: File;
  progress: number;
  status: "pending" | "uploading" | "done" | "error";
  previewData?: string[][];
}

export default function UploadPage() {
  const [files, setFiles] = useState<FileWithProgress[]>([]);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [uploading, setUploading] = useState(false);

  const MAX_FILE_SIZE_MB = 30;
  const MAX_FILES = 16;
  const API_URL = process.env.NEXT_PUBLIC_API_URL;


  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      const newFiles: FileWithProgress[] = [];
      const newWarnings: string[] = [];

      for (const file of acceptedFiles) {
        if (files.length + newFiles.length >= MAX_FILES) {
          newWarnings.push(`Max ${MAX_FILES} files allowed`);
          break;
        }
        if (
          files.find((f) => f.file.name === file.name) ||
          newFiles.find((f) => f.file.name === file.name)
        ) {
          newWarnings.push(`${file.name} already added`);
          continue;
        }
        if (file.size / 1024 / 1024 > MAX_FILE_SIZE_MB) {
          newWarnings.push(`${file.name} too large`);
          continue;
        }

        newFiles.push({ file, progress: 0, status: "pending" });
      }

      setWarnings(newWarnings);
      setFiles((prev) => [...prev, ...newFiles]);
    },
    [files]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": [".xlsx"],
      "application/vnd.ms-excel": [".xls"],
    },
    multiple: true,
  });


  const removeFile = (index: number) => setFiles((prev) => prev.filter((_, i) => i !== index));
  const clearAllFiles = () => { setFiles([]); setWarnings([]); };


const uploadSingleFile = async (fileWrapper: FileWithProgress, index: number) => {
  const formData = new FormData();
  formData.append("files", fileWrapper.file);

  try {

    setFiles((prev) => {
      const updated = [...prev];
      updated[index] = { ...updated[index], status: "uploading", progress: 0 };
      return updated;
    });

    const res = await axios.post(`${API_URL}/upload`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (event) => {
        if (event.total) {
          const progress = Math.round((event.loaded * 100) / event.total);
          setFiles((prev) => {
            const updated = [...prev];
            updated[index].progress = progress;
            return updated;
          });
        }
      },
    });

    const data = res.data;

    
      if (data.errors?.length > 0) {
        data.errors.forEach((err: any) => {
          const missingCols = err.missing_columns?.join(", ");
          const msg = missingCols 
            ? `${err.file} missing columns: ${missingCols}` 
            : `${err.file}: ${err.error}`;

          setWarnings((prev) =>
            prev.includes(msg) ? prev : [...prev, `⚠ ${msg}`]
          );
        });
      


      setFiles((prev) => {
        const updated = [...prev];
        updated[index].status = "error";
        updated[index].progress = 0;
        return updated;
      });

      return; // ⛔ STOP here
    }


    if (data.error) {
      let msg = "";

      if (data.missing_columns) {
        const missingCols = data.missing_columns.join(", ");
        msg += ` missing: ${missingCols}`;
      }

      if (data.facilities_found) {
        const facilities = data.facilities_found.join(", ");
        msg += msg
          ? `\n contains multiple facilities: ${facilities}`
          : ` contains multiple facilities: ${facilities}`;
      }

      setFiles((prev) => {
        const updated = [...prev];
        updated[index].status = "error";
        updated[index].progress = 0;
        return updated;
      });

      setWarnings((prev) => {
        const warningMsg = `${fileWrapper.file.name}${msg}`;
        return prev.includes(warningMsg)
          ? prev
          : [...prev, ` ${warningMsg}`];
      });

      return;
    }


    setFiles((prev) => {
      const updated = [...prev];
      updated[index].status = "done";
      updated[index].progress = 100;
      return updated;
    });

    toast.success(`Uploaded: ${fileWrapper.file.name}`);
  } catch (err: any) {
    let message = `Failed: ${fileWrapper.file.name}`;


    if (err.response?.data?.missing_columns) {
      const missingCols = err.response.data.missing_columns.join(", ");
      message = `${fileWrapper.file.name} missing: ${missingCols}`;
    } else if (err.response?.data?.facilities_found?.length > 1) {
      message = `${fileWrapper.file.name} contains multiple facilities: ${err.response.data.facilities_found.join(", ")}`;
    } else if (err.response?.data?.error) {
      message = err.response.data.error;
    }


    setFiles((prev) => {
      const updated = [...prev];
      updated[index].status = "error";
      updated[index].progress = 0;
      return updated;
    });

    setWarnings((prev) => {
      return prev.includes(message) ? prev : [...prev, `⚠ ${message}`];
    });

    toast.error(message);
  }
};
 


  const uploadFiles = async () => {
    if (!files.length || uploading) return;
    setUploading(true);

    const uploadPromises = files.map((fileWrapper, i) =>
      fileWrapper.status === "pending" || fileWrapper.status === "error"
        ? uploadSingleFile(fileWrapper, i)
        : Promise.resolve()
    );

    await Promise.all(uploadPromises);
    setUploading(false);
  };


  const retryFile = (index: number) => uploadSingleFile(files[index], index);
  const retryAllFailed = () => {
    files.forEach((f, i) => {
      if (f.status === "error") retryFile(i);
    });
  };


  const togglePreviewExcel = async (index: number) => {
    setFiles((prev) => {
      const updated = [...prev];
      if (updated[index].previewData) updated[index].previewData = undefined;
      return updated;
    });

    if (!files[index].previewData) {
      try {
        const data = await files[index].file.arrayBuffer();
        const workbook = XLSX.read(data);
        const firstSheet = workbook.Sheets[workbook.SheetNames[0]];
        const rows = XLSX.utils.sheet_to_json(firstSheet, { header: 1 });
        const previewRows = rows.slice(0, 5) as string[][];
        setFiles((prev) => {
          const updated = [...prev];
          updated[index].previewData = previewRows;
          return updated;
        });
      } catch {
        toast.error("Failed to read Excel preview");
      }
    }
  };


  const totalSize = files.length ? files.reduce((acc, f) => acc + f.file.size, 0) / 1024 / 1024 : 0;
  const stats = {
    total: files.length,
    size: totalSize.toFixed(2),
    ready: files.filter(f => f.status === "pending").length,
    uploading: files.filter(f => f.status === "uploading").length,
    done: files.filter(f => f.status === "done").length,
    failed: files.filter(f => f.status === "error").length
  };

  const statColors = {
    total: { text: "text-blue-700", bg: "bg-blue-100" },
    size: { text: "text-gray-700", bg: "bg-gray-100" },
    ready: { text: "text-yellow-700", bg: "bg-yellow-100" },
    uploading: { text: "text-purple-700", bg: "bg-purple-100" },
    done: { text: "text-green-700", bg: "bg-green-100" },
    failed: { text: "text-red-700", bg: "bg-red-100" },
  };

  return (
    <div className="min-h-screen w-full px-4 py-10" style={{ fontFamily: "'Ubuntu','Inter',sans-serif" }}>
      <ToastContainer />
      <div className="max-w-6xl mx-auto">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Upload Files</h2>

   
        <div className="mb-8">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300
              ${isDragActive ? "border-blue-500 bg-blue-50 scale-[1.02]" : "border-gray-300 hover:bg-gray-50 hover:border-blue-400"}`}
          >
            <input {...getInputProps()} />
            <FiUploadCloud className="mx-auto text-6xl text-blue-500 mb-2" />
            <p className="text-sm text-gray-600 font-medium">Drag & drop files here or click to select</p>
            <p className="text-xs text-gray-400 mt-1">Max {MAX_FILES} files, each up to {MAX_FILE_SIZE_MB} MB</p>
          </div>

          {warnings.length > 0 && (
            <div className="mt-4 space-y-1">
              {warnings.map((w, i) => (
                <p key={i} className="text-red-500 text-sm">⚠ {w}</p>
              ))}
            </div>
          )}
        </div>


        <div className="mb-1 text-sm text-gray-600">
          Overview of your uploaded files: total files, total size, status counts (ready, uploading, done, failed)
        </div>
        <div className="mb-6 grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-4">
          {Object.entries(stats).map(([key, value]) => (
            <div
              key={key}
              className={`p-3 rounded-lg flex flex-col items-center justify-center border border-gray-50 ${statColors[key as keyof typeof statColors].bg}`}
            >
              <span className={`text-lg font-bold ${statColors[key as keyof typeof statColors].text}`}>
                {value}
              </span>
              <span className="text-xs uppercase">{key}</span>
            </div>
          ))}
        </div>


        {files.length > 0 && (
          <div className="mt-6 bg-white shadow rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-2">
              Your uploaded files with status, progress, and preview (click "Preview" to see first 5 rows)
            </p>
            <div className="border-t border-gray-200 mt-2">
              {files.map((fileWrapper, index) => (
                <div key={index} className="flex flex-col gap-2 py-3 border-b border-gray-200 hover:bg-gray-50/20 transition">
                  <div className="flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-4">
                    <FaFileExcel className="text-green-600 text-xl sm:text-2xl" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm truncate">{fileWrapper.file.name}</p>
                      <p className="text-xs text-gray-400">{(fileWrapper.file.size / 1024 / 1024).toFixed(2)} MB</p>
                    </div>

                    {/* Progress Bar */}
                    <div className="flex-1 sm:flex-none w-full sm:w-40">
                      <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden relative">
                        <div
                          className={`h-1.5 transition-all ${fileWrapper.status === "done" ? "bg-green-500" : fileWrapper.status === "error" ? "bg-red-500" : "bg-blue-500"}`}
                          style={{ width: `${fileWrapper.progress}%`, minWidth: "2px" }}
                        />
                      </div>
                    </div>

                    <span className={`text-xs w-16 text-right ${fileWrapper.status === "done" ? "text-green-500" : fileWrapper.status === "error" ? "text-red-500" : "text-gray-500"}`}>
                      {fileWrapper.status === "done" ? "Done" : fileWrapper.status === "error" ? "Failed" : `${fileWrapper.progress}%`}
                    </span>

                    {/* ACTION BUTTONS */}
                    <div className="flex gap-2">
                      <button
                        onClick={() => togglePreviewExcel(index)}
                        disabled={uploading}
                        className="bg-blue-100 text-blue-700 hover:bg-blue-200 px-2 py-1 rounded text-xs flex items-center gap-1 disabled:text-gray-400 disabled:bg-gray-100 disabled:cursor-not-allowed"
                      >
                        Preview
                      </button>

                      {fileWrapper.status === "error" ? (
                        <button
                          onClick={() => retryFile(index)}
                          disabled={uploading}
                          className="bg-yellow-100 text-yellow-700 hover:bg-yellow-200 px-2 py-1 rounded text-xs flex items-center gap-1 disabled:text-gray-400 disabled:bg-gray-100 disabled:cursor-not-allowed"
                        >
                          Retry
                        </button>
                      ) : (
                        <span className="w-[60px]"></span>
                      )}

                      <button
                        onClick={() => removeFile(index)}
                        disabled={uploading}
                        className="bg-red-100 text-red-600 hover:bg-red-200 px-2 py-1 rounded text-xs flex items-center disabled:text-gray-400 disabled:bg-gray-100 disabled:cursor-not-allowed"
                      >
                        Trash
                      </button>
                    </div>
                  </div>

                
                  {fileWrapper.previewData && (
                    <div className="overflow-auto mt-2 border rounded bg-gray-50 p-2 text-xs">
                      <table className="table-auto border-collapse w-full">
                        <thead>
                          <tr className="bg-gray-200">
                            {fileWrapper.previewData[0].map((_, cellIndex) => (
                              <th key={cellIndex} className="border px-2 py-1 text-gray-700">
                                Column {cellIndex + 1}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {fileWrapper.previewData.map((row, rowIndex) => (
                            <tr key={rowIndex} className="border-b border-gray-200">
                              {row.map((cell, cellIndex) => (
                                <td key={cellIndex} className="border px-2 py-1 text-gray-700">{cell}</td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}


        <div className="mt-4 flex flex-col sm:flex-row sm:items-center gap-2">
          <button
            onClick={uploadFiles}
            disabled={files.length === 0 || uploading}
            className="flex-1 sm:flex-none bg-blue-500 text-white px-5 py-2 rounded-lg text-sm hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed disabled:opacity-70 flex items-center justify-center gap-2"
          >
            <FaUpload /> {uploading ? "Uploading..." : "Upload"}
          </button>

          <button
            onClick={clearAllFiles}
            disabled={files.length === 0 || uploading}
            className="flex-1 sm:flex-none bg-red-500 text-white px-5 py-2 rounded-lg text-sm hover:bg-red-600 disabled:bg-gray-300 disabled:cursor-not-allowed disabled:opacity-70 flex items-center justify-center gap-2"
          >
            <FaTrash /> Clear All
          </button>

          <button
            onClick={retryAllFailed}
            disabled={files.length === 0 || uploading || files.every(f => f.status !== "error")}
            className="flex-1 sm:flex-none bg-yellow-500 text-white px-5 py-2 rounded-lg text-sm hover:bg-yellow-600 disabled:bg-gray-300 disabled:cursor-not-allowed disabled:opacity-70 flex items-center justify-center gap-2"
          >
            <FaRedo /> Retry Failed
          </button>
        </div>
      </div>
    </div>
  );
}