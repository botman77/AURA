



"use client";

import React, { useCallback, useState, useEffect } from "react";
import { useDropzone } from "react-dropzone";
import axios from "axios";
import { FaFileExcel, FaTrash, FaUpload, FaEye, FaRedo } from "react-icons/fa";
import { FiUploadCloud } from "react-icons/fi";
import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";
import { IoWarningOutline } from "react-icons/io5";
import { FaSearch } from "react-icons/fa";
import {
  FaDatabase,
  FaHdd,
  FaClock,
  FaSpinner,
  FaCheckCircle,
  FaTimesCircle,
} from "react-icons/fa";
import { getApiUrl } from "@/lib/api";

interface FileWithProgress {
  file: File;
  progress: number;
  status: "pending" | "uploading" | "done" | "error";
  showErrors?: boolean; // <-- new
}
type NetworkStatus = {
  internet: boolean;
  server: boolean;
  quality: "online" | "poor" | "offline";
};

type ErrorItem = {
  file: string;
  error: string;
};

type WarningItem = {
  file: string;
  warning: string;
  rows?: number[];
};

type BackendError = {
  file: string;
  error: string;
  future_date_rows?: number[];
  missing_columns?: string[];
};

type BackendWarning = {
  file: string;
  warning: string;
  rows?: number[];
};



export default function UploadPage() {
  const [files, setFiles] = useState<FileWithProgress[]>([]);
  // const [warnings, setWarnings] = useState<string[]>([]);
  // const [warnings, setWarnings] = useState<WarningItem[]>([]);
  const [uploading, setUploading] = useState(false);
  const [modalFileIndex, setModalFileIndex] = useState<number | null>(null);
  // const fileName = encodeURIComponent(files[modalFileIndex!]?.file?.name);
  const fileName = files[modalFileIndex!]?.file?.name || "";
  const [search, setSearch] = useState("");
  // const [errors, setErrors] = useState<ErrorItem[]>([]);
  const [warnings, setWarnings] = useState<BackendWarning[]>([]);
  const [errors, setErrors] = useState<BackendError[]>([]);
  const [filterType, setFilterType] = useState<"all" | "errors" | "warnings">("all");
  const [isUploadClosed, setIsUploadClosed] = useState(false);
  const [countdown, setCountdown] = useState("");
  
  
  
  const backendErrors = errors || [];
  const backendWarnings = warnings || [];
  
  const [networkStatus, setNetworkStatus] = useState<NetworkStatus>({
    internet: true,
    server: true,
    quality: "online",
  });
  const MAX_FILE_SIZE_MB = 30;
  const MAX_FILES = 16;
  const API_URL = process.env.NEXT_PUBLIC_API_URL;



  const highlightText = (text: string, query: string): React.ReactNode => {
  if (!text) return "";
  if (!query) return text;

  const safeQuery = query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); // escape regex chars
  const parts = text.split(new RegExp(`(${safeQuery})`, "gi"));

  return parts.map((part, i) => {
    const isMatch =
      part.toLowerCase() === query.toLowerCase() && query.length > 0;

    return isMatch ? (
      <span key={i} className="bg-blue-200 px-1 rounded">
        {part}
      </span>
    ) : (
      <span key={i}>{part}</span>
      );
    });
  };



  const categorizeIssue = (message: string) => {
    const lower = message.toLowerCase();

    if (
      lower.includes("missing") ||
      lower.includes("invalid") ||
      lower.includes("must be a positive number") ||
      lower.includes("contains multiple facilities")
    ) {
      return {
        type: "error",
        label: `❌ Error: ${message}`,
      };
    }

    if (
      lower.includes("future dates") ||
      lower.includes("contains") ||
      lower.includes("warning")
    ) {
      return {
        type: "warning",
        label: `⚠ Warning: ${message}`,
      };
    }

    return {
      type: "warning",
      label: `⚠ ${message}`,
    };
  };


  useEffect(() => {
    runChecks(); 
    

    const interval = setInterval(runChecks, 5000); // keep checking

    const handleOnline = () => runChecks();
    const handleOffline = () =>
      setNetworkStatus({
      internet: false,
      server: false,
      quality: "offline",
    });

    window.addEventListener("online", handleOnline);
    window.addEventListener("offline", handleOffline);

    return () => {
      clearInterval(interval);
      window.removeEventListener("online", handleOnline);
      window.removeEventListener("offline", handleOffline);
    };
  }, [API_URL]);


  
  useEffect(() => {
    let interval: ReturnType<typeof setInterval>;

    const fetchStatus = async () => {
      try {
        const res = await fetch(`${API_URL}/upload-status`);
        const data = await res.json();

        setIsUploadClosed(!data.is_open);

        const updateCountdown = () => {
          const now = new Date().getTime();

          let targetTime: number | null = null;

          if (data.is_open && data.next_close_time) {
            targetTime = new Date(data.next_close_time).getTime();
          }

          if (!data.is_open && data.next_open_time) {
            targetTime = new Date(data.next_open_time).getTime();
          }

          if (!targetTime) {
            setCountdown("");
            return;
          }

          const diff = targetTime - now;

          if (diff <= 0) {
            setCountdown("");
            return;
          }

          const totalSeconds = Math.floor(diff / 1000);
          const hours = Math.floor(totalSeconds / 3600);
          const minutes = Math.floor((totalSeconds % 3600) / 60);
          const seconds = totalSeconds % 60;

          setCountdown(
            data.is_open
              ? `Closes in ${hours}h ${minutes}m ${seconds}s`
              : `Opens in ${hours}h ${minutes}m ${seconds}s`
          );
        };

        updateCountdown();
        interval = setInterval(updateCountdown, 1000);

      } catch (err) {
        console.error("Failed to fetch status", err);
      }
    };

    fetchStatus();

    return () => {
      if (interval) clearInterval(interval);
    };
  }, []);


  useEffect(() => {
    let interval: ReturnType<typeof setInterval>;

    const fetchStatus = async () => {
      try {
        // const API_URL = await getApiUrl();
        const res = await fetch(`${API_URL}/upload-status`);
        const data = await res.json();

        setIsUploadClosed(!data.is_open);
      } catch (err) {
        console.error("Failed to fetch status", err);
      }
    };

    fetchStatus(); 

    interval = setInterval(fetchStatus, 15000); 
    // 🔥 refresh every 15 seconds

    return () => clearInterval(interval);
  }, []);



    const onDrop = useCallback(
      (acceptedFiles: File[]) => {
        const newFiles: FileWithProgress[] = [];
        const newWarnings: WarningItem[] = [];

        for (const file of acceptedFiles) {
          if (files.length + newFiles.length >= MAX_FILES) {
            newWarnings.push({
              file: file.name,
              warning: `Max ${MAX_FILES} files allowed`,
            });
            break;
          }

          if (
            files.find((f) => f.file.name === file.name) ||
            newFiles.find((f) => f.file.name === file.name)
          ) {
            newWarnings.push({
              file: file.name,
              warning: `${file.name} already added`,
            });
            continue;
          }

          if (file.size / 1024 / 1024 > MAX_FILE_SIZE_MB) {
            newWarnings.push({
              file: file.name,
              warning: `${file.name} too large`,
            });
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
    disabled: uploading, 
  });


  const removeFile = (index: number) => setFiles((prev) => prev.filter((_, i) => i !== index));
  const clearAllFiles = () => { setFiles([]); setWarnings([]); };



  const getFileHealth = (fileName: string) => {
    const fileWarnings = warnings.filter((w) => w.file === fileName);
    const fileErrors = errors.filter((e) => e.file === fileName);

    const count = fileWarnings.length + fileErrors.length;

    if (count === 0) {
      return {
        label: "Clean",
        color: "bg-green-500",
        textColor: "text-green-600",
        count,
      };
    }

    if (fileErrors.length > 0 || count > 5) {
      return {
        label: "Critical",
        color: "bg-red-500",
        textColor: "text-red-600",
        count,
      };
    }

    return {
      label: "Warning",
      color: "bg-yellow-500",
      textColor: "text-yellow-600",
      count,
    };
  };



    const runChecks = async () => {
    const browserOnline = navigator.onLine;

    if (!browserOnline) {
      setNetworkStatus({
        internet: false,
        server: false,
        quality: "offline",
      });
      return;
    }

    try {
      const start = Date.now();

      const res = await fetch("https://1.1.1.1/cdn-cgi/trace", {
        cache: "no-store",
      });

      const duration = Date.now() - start;

      const internetOK = res.ok;
      // const API_URL = await getApiUrl();
      const serverOK = internetOK
        ? await axios
            .get(`${API_URL}/health`, { timeout: 3000 })
            .then(() => true)
            .catch(() => false)
        : false;

      let quality: "online" | "poor" | "offline" = "online";

      if (!internetOK || !serverOK) {
        quality = "offline";
      } else if (duration > 1500) {
        quality = "poor";
      }

      setNetworkStatus({
        internet: internetOK,
        server: serverOK,
        quality,
      });
    } catch {
      setNetworkStatus({
        internet: false,
        server: false,
        quality: "offline",
      });
    }
  };




const uploadSingleFile = async (fileWrapper: FileWithProgress, index: number) => {
  const formData = new FormData();
  formData.append("files", fileWrapper.file);

  try {
    setFiles((prev) => {
      const updated = [...prev];
      updated[index] = { ...updated[index], status: "uploading", progress: 0 };
      return updated;
    });

    // const API_URL = await getApiUrl();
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

    if (data.warnings?.length > 0) {
      setWarnings((prev) => {
        const merged = [...prev];

        data.warnings.forEach((w: any) => {
          const exists = merged.some(
            (x) => x.file === w.file && x.warning === w.warning
          );

          if (!exists) {
            merged.push({
              file: w.file,
              warning: w.warning,
            });
          }
        });

        return merged;
      });
    }
    if (data.errors?.length > 0) {
      setErrors((prev) => {
        const merged = [...prev];

        data.errors.forEach((err: any) => {
          const msg = err.missing_columns?.length
            ? `${err.file} missing columns: ${err.missing_columns.join(", ")}`
            : err.error;

          const exists = merged.some(
            (x) => x.file === err.file && x.error === err.error
          );

          if (!exists) {
            merged.push({
              file: err.file,
              error: msg,
            });
          }
        });

        return merged;
      });

      // mark file error
      setFiles((prev) => {
        const updated = [...prev];
        updated[index].status = "error";
        updated[index].progress = 0;
        return updated;
      });

      return;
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
      const newItem = {
        file: fileWrapper.file.name,
        warning: msg,
      };

      const exists = prev.some(
        (w) => w.file === newItem.file && w.warning === newItem.warning
      );

      return exists ? prev : [...prev, newItem];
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
      const newItem = {
        file: fileWrapper.file.name,
        warning: message,
      };

      const exists = prev.some(
        (w) => w.file === newItem.file && w.warning === newItem.warning
      );

      return exists ? prev : [...prev, newItem];
    });
    toast.error(message);
    }
    };


  const sortUploadFiles = (files: FileWithProgress[]) => {
    const htsFiles = files.filter(f =>
      f.file.name.toLowerCase().includes("hts")
    );

    const radetFiles = files.filter(f =>
      f.file.name.toLowerCase().includes("radet")
    );

    const otherFiles = files.filter(
      f =>
        !f.file.name.toLowerCase().includes("hts") &&
        !f.file.name.toLowerCase().includes("radet")
    );

    return [...htsFiles, ...radetFiles, ...otherFiles];
  };


  const uploadFiles = async () => {
    if (!files.length || uploading) return;

    setUploading(true);
    const orderedFiles = sortUploadFiles(files);

    const uploadPromises = orderedFiles.map((fileWrapper, i) =>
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

  const toggleErrorView = (index: number) => {
    setModalFileIndex((prev) => (prev === index ? null : index));
  };


  // STATS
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
      <div className="min-h-screen w-full px-6 py-10 bg-white">
        <ToastContainer />

        <div className="max-w-[1700px] mx-auto space-y-6">
          
          <div className="flex items-center justify-between">


            <div className="space-y-1">
              <p className="text-xs uppercase tracking-wider text-gray-400 font-medium">
                Data Upload
              </p>


              <h2 className="text-xl font-semibold text-gray-800 leading-tight">
                Upload Files
              </h2>

              <p className="text-sm text-gray-500">
                Drag, validate and process your files
              </p>
            </div>
          

            <button
              onClick={uploadFiles}
              disabled={files.length === 0 || uploading || isUploadClosed}
              className="
                px-3 py-[5px] text-xs rounded transition flex items-center gap-1
            
       
           
                bg-black text-white
                hover:bg-neutral-900
                transition
                disabled:opacity-40 disabled:cursor-not-allowed
              "
            >
              <FaUpload size={10} />
              Upload
            </button>
          

          </div>

          <div className="mb-8">
            <div
              {...getRootProps()}
              className={`
                border border-gray-200
                rounded-xl
                p-8
                text-center
                cursor-pointer
                bg-white
                transition-all duration-200

                ${isDragActive
                  ? "border-gray-400 bg-gray-50 scale-[1.01]"
                  : "hover:bg-gray-50 hover:border-gray-300"
                }
              `}
            >
              <input {...getInputProps()} />

              <FiUploadCloud className="mx-auto text-4xl text-gray-400 mb-3" />

              <p className="text-lg font-medium text-gray-700">
                Drag & drop files here or click to upload
              </p>

              <p className="text-sm text-gray-400 mt-1">
                Max {MAX_FILES} files • {MAX_FILE_SIZE_MB}MB each
              </p>

            </div>


   
            </div>
            <div className="mb-3">
              <h2 className="text-sm font-semibold text-gray-800">
                Overview
              </h2>
              <p className="text-sm text-gray-500 mt-1">
                Summary of your uploaded files including total count, size,
                processing status, and validation results.
              </p>
            </div>

            <div className="mb-6 flex flex-col md:flex-row gap-4">

            
              <div className="bg-white border border-gray-100 rounded-xl w-full md:max-w-xs overflow-hidden">
                

                <div className="px-4 py-3 border-b border-gray-100 bg-white">
                  <h3 className="text-xs font-semibold tracking-wider text-gray-500 uppercase">
                    File Statistics
                  </h3>
                </div>

                <div className="p-4 space-y-4">

                  {[
                    { label: "Total", value: stats.total, icon: FaDatabase },
                    { label: "Size", value: `${stats.size} MB`, icon: FaHdd },
                    { label: "Ready", value: stats.ready, icon: FaClock },
                    { label: "Uploading", value: stats.uploading, icon: FaSpinner },
                    { label: "Done", value: stats.done, icon: FaCheckCircle },
                    { label: "Failed", value: stats.failed, icon: FaTimesCircle },
                  ].map((item, i) => (
                    <div key={i} className="flex justify-between items-center">

                      <div className="flex items-center gap-2 text-sm text-gray-600">
                        <item.icon className="text-gray-400 text-sm" />
                        {item.label}
                      </div>

                      <span className="text-sm font-medium text-gray-800">
                        {item.value}
                      </span>

                    </div>
                  ))}

                </div>
              </div>

              <div className="flex-1 bg-white border border-gray-100 rounded-xl overflow-hidden">

                <div className="px-4 py-3 border-b border-gray-100 bg-white">
                  <h3 className="text-xs font-semibold tracking-wider text-gray-500 uppercase">
                    Live System Insight
                  </h3>
                </div>

                <div className="p-4 space-y-4">

                  <div className="flex justify-between items-center">

                    <span className="text-sm text-gray-600">
                      Network Status
                    </span>

                    <span className={`text-xs px-2 py-1 rounded-md border
                      ${
                        networkStatus.quality === "online"
                          ? "text-green-700 border-green-200 bg-green-50"
                          : networkStatus.quality === "poor"
                          ? "text-yellow-700 border-yellow-200 bg-yellow-50"
                          : "text-red-700 border-red-200 bg-red-50"
                      }`}
                    >
                      {networkStatus.quality === "online"
                        ? "Online"
                        : networkStatus.quality === "poor"
                        ? "Poor"
                        : "Offline"}
                    </span>

                  </div>

                  <div className="flex justify-between items-center">

                    <span className="text-sm text-gray-600">
                      Last Upload
                    </span>

                    <span className="text-sm text-gray-800 truncate max-w-[200px] text-right">
                      {files.length > 0 ? files[files.length - 1].file.name : "None"}
                    </span>

                  </div>

                  <div className="flex justify-between items-center">

                    <span className="text-sm text-gray-600">
                      Success Rate
                    </span>


                    <span className="text-sm font-medium text-gray-900">
                      {stats.total ? Math.round((stats.done / stats.total) * 100) : 0}%
                    </span>

                  </div>

                  <div className="flex justify-between items-center">
                    
                    <span className="text-sm text-gray-600">
                      Upload Status
                    </span>

                    <span className={`text-sm font-medium ${
                      isUploadClosed ? "text-red-500" : "text-green-500"
                    }`}>
                      {isUploadClosed ? "CLOSED" : "OPEN"}
                      {countdown ? ` • ${countdown}` : ""}
                    </span>

                  </div>


                  {stats.failed > 0 && (
                    <div className="p-3 rounded-lg border border-red-100 bg-white">

                      <p className="text-sm text-red-600">
                        ⚠ {stats.failed} file(s) failed upload
                      </p>

                    </div>
                  )}

                </div>
              </div>

            </div>
    
        

      {files.length > 0 && (
      <div className="mt-6 border border-gray-100 rounded-lg overflow-hidden bg-white">

        <div className="px-4 py-3 border-b border-gray-100 bg-white">
          <p className="text-sm font-semibold text-gray-800">
            Uploaded Files
          </p>
          <p className="text-xs text-gray-500">
            Preview, status, and actions
          </p>
        </div>

        <div className="grid grid-cols-12 px-4 py-2 border-b border-gray-100 bg-white text-xs font-medium text-gray-500 uppercase tracking-wide">

          <div className="col-span-4">File</div>
          <div className="col-span-2">Size</div>
          <div className="col-span-2">Progress</div>
          <div className="col-span-1 text-center">Issues</div>
          <div className="col-span-1 text-right">Status</div>
          <div className="col-span-2 text-right">Actions</div>

        </div>

      <div>
        {files.map((fileWrapper, index) => (
          <div
            key={index}
            className={`grid grid-cols-12 items-center px-3 py-3 border-b border-gray-100 transition gap-x-4
              ${index % 2 === 0 ? "bg-white" : "bg-gray-50"}
              hover:bg-gray-100
            `}
          >
            <div className="col-span-4 flex items-center gap-2 min-w-0">

              <FaFileExcel className="text-gray-400 text-sm" />

              <span className="text-sm text-gray-700 truncate">
                {fileWrapper.file.name}
              </span>

            </div>


            <div className="col-span-2 text-sm text-gray-700">
            {(fileWrapper.file.size / 1024 / 1024).toFixed(2)} MB
          </div>


            <div className="col-span-2">
              <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
                <div
                  className={`h-1.5 transition-all ${
                    fileWrapper.status === "done"
                      ? "bg-green-500"
                      : fileWrapper.status === "error"
                      ? "bg-red-500"
                      : "bg-blue-500"
                  }`}
                  style={{ width: `${fileWrapper.progress}%` }}
                />
              </div>
            </div>

            <div className="col-span-1 flex justify-center">
              {(() => {
                const health = getFileHealth(fileWrapper.file.name);

                return (
                  <span
                  className={`px-1 py-[1px] text-[10px] font-medium rounded-full text-white ${health.color}`}
                  >
                    {health.count}
                  </span>
                );
              })()}
            </div>

            <div className="col-span-1 text-right text-sm pr-1">
              {fileWrapper.status === "done" && (
                <span className="text-green-600 font-medium">Done</span>
              )}

              {fileWrapper.status === "error" && (
                <span className="text-red-600 font-medium">Failed</span>
              )}

              {fileWrapper.status !== "done" &&
                fileWrapper.status !== "error" && (
                  <span className="text-gray-600">
                    {fileWrapper.progress}%
                  </span>
                )}
            </div>


            <div className="col-span-2 flex justify-end items-center gap-2 pl-0">
              {fileWrapper.status === "error" && (
                <button
                  onClick={() => retryFile(index)}
                  disabled={uploading}
                  className="p-1 rounded hover:bg-gray-50 text-yellow-600 hover:text-yellow-700 transition disabled:opacity-40 disabled:cursor-not-allowed"            title="Retry"
                >
                  <FaRedo size={14} />
                </button>
              )}

              {(() => {
                const fileName = fileWrapper.file.name;

              const fileWarnings = warnings.filter(
                (w) => w.file === fileName
              );

              const hasWarnings = fileWarnings.length > 0;

                return (
                  (fileWrapper.status === "error" || hasWarnings) && (
                    <button
                      onClick={() => toggleErrorView(index)}
                      disabled={uploading}
                      className="p-1.5 rounded hover:bg-gray-100 text-gray-500 hover:text-gray-700 transition disabled:text-gray-300"
                      title="View Issues"
                    >
                      <FaEye size={14} />
                    </button>
                  )
                );
              })()}

              <button
                onClick={() => removeFile(index)}
                disabled={uploading}
              className="p-1 rounded hover:bg-gray-50 text-gray-500 hover:text-red-600 transition disabled:opacity-40 disabled:cursor-not-allowed"
                title="Delete"
              >
                <FaTrash size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>

      </div>
    )}

    <div className="mt-4 flex gap-2">

      <button
        onClick={clearAllFiles}
        disabled={files.length === 0 || uploading}
        className="px-4 py-2 rounded-md text-sm font-medium flex items-center gap-2
          bg-gray-100 text-gray-700 hover:bg-gray-200
          transition disabled:opacity-40 disabled:cursor-not-allowed"
      >
        <FaTrash size={14} />
        Clear
      </button>

      <button
        onClick={retryAllFailed}
        disabled={files.length === 0 || uploading}
        className="px-4 py-2 rounded-md text-sm font-medium flex items-center gap-2
          bg-gray-100 text-gray-700 hover:bg-gray-200
          transition disabled:opacity-40 disabled:cursor-not-allowed"
      >
        <FaRedo size={14} />
        Retry
      </button>

    </div>
      </div>

      <div className="mt-4 flex flex-col sm:flex-row sm:items-center gap-3">
      </div>
        {modalFileIndex !== null && files[modalFileIndex] && (() => {
           const fileName = files[modalFileIndex].file.name; 

          const fileIssues = warnings.filter(
            (w) => w.file === fileName
          );

          
          const fileErrors = backendErrors.filter((e) => e.file === fileName);
          const fileWarnings = backendWarnings.filter((w) => w.file === fileName);

          const totalErrors = fileErrors.length;
          const totalWarnings = fileWarnings.length;

          const warningCount = fileErrors.length + fileWarnings.length;

          const health =
            warningCount === 0
              ? { label: "Healthy", color: "bg-green-500", score: 100 }
              : warningCount <= 5
              ? { label: "Needs Attention", color: "bg-yellow-500", score: 70 }
              : { label: "Critical", color: "bg-red-500", score: 30 };

          const allIssues = [
            ...fileErrors.map((e) => ({ type: "error", message: e.error })),
            ...fileWarnings.map((w) => ({ type: "warning", message: w.warning })),
          ];

          const filteredIssues = allIssues
          .filter((item) => {
            if (filterType === "errors") return item.type === "error";
            if (filterType === "warnings") return item.type === "warning";
            return true; // "all"
          })
          .filter((item) =>
            item.message.toLowerCase().includes(search.toLowerCase())
          );

        return (
         <div className="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">


            <div className="w-full max-w-6xl max-h-[85vh] rounded-xl bg-white border border-gray-100 shadow-lg flex flex-col overflow-hidden">

  
             <div className="px-4 py-3 flex items-center justify-between border-b border-gray-100 bg-white">

              <div className="flex items-center gap-3">

              <IoWarningOutline className="text-yellow-400 text-xl" />

              <div>
                <p className="text-sm font-semibold text-gray-800 truncate max-w-[260px]">
                  {fileName || "Unknown file"}
                </p>

                <p className="text-xs text-gray-500">
                  Validation overview
                </p>
              </div>

            </div>

              <div className="flex items-center gap-2">

                <span className={`px-2 py-0.5 text-[10px] font-medium rounded-full text-white ${health.color}`}>
                  {health.label}
                </span>

                <span className={`
                  px-2 py-0.5 text-[10px] font-medium rounded-full border
                  ${
                    warningCount === 0
                      ? "bg-green-50 text-green-700 border-gray-200"
                      : warningCount <= 5
                      ? "bg-yellow-50 text-yellow-700 border-gray-200"
                      : "bg-red-50 text-red-700 border-gray-200"
                  }
                `}>
                  {warningCount} issue{warningCount !== 1 ? "s" : ""} found
                </span>

              </div>
              </div>

   
            <div className="px-4 py-2 bg-white border-b border-gray-100">

              <div className="flex justify-between text-xs text-gray-500 mb-1">
                <span>Validation Status</span>
              </div>

              <div className="w-full h-1.5 bg-gray-100 rounded-full overflow-hidden">
                <div
                  className={`h-full transition-all duration-500 rounded-full ${health.color}`}
                  style={{
                    width:
                      warningCount === 0
                        ? "100%"
                        : warningCount <= 5
                        ? "70%"
                        : "30%",
                  }}
                />
              </div>

            </div>

 
             <div className="p-4 flex-1 overflow-y-auto bg-white space-y-2">
                


              <div className="flex justify-between items-center bg-gray-50 p-3 rounded-lg border border-gray-100">
                

                <div className="text-sm text-gray-600 truncate max-w-[40%]">
                  File: <span className="font-medium text-gray-800">{fileName}</span>
                </div>


                <div className="flex items-center gap-4 text-sm text-gray-600">

      
                  <div className="flex items-center gap-1">
                    <span className="text-gray-500">Score:</span>
                    <span className="font-semibold text-gray-800">{health.score}/100</span>
                  </div>

                  <div className="h-4 w-px bg-gray-200" />

         
                  <div className="flex items-center gap-1">
                    <span className="font-semibold text-red-500">{totalErrors}</span>
                    <span className="text-gray-500">Errors</span>
                  </div>

                  <div className="h-4 w-px bg-gray-200" />

           
                  <div className="flex items-center gap-1">
                    <span className="font-semibold text-yellow-500">{totalWarnings}</span>
                    <span className="text-gray-500">Warnings</span>
                  </div>

                </div>
              </div>

  
              {warningCount > 0 && (
                <div className="w-full space-y-3">

      
                  <div className="relative w-full">
                    <FaSearch className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm" />

                    <input
                      value={search}
                      onChange={(e) => setSearch(e.target.value)}
                      placeholder="Search issues..."
                      className="w-full pl-9 pr-3 py-2 text-sm text-gray-700 bg-white
                      border border-gray-200 rounded-lg outline-none
                      focus:border-gray-300 focus:ring-2 focus:ring-gray-100 transition"
                    />
                  </div>

   
                  <div className="flex gap-2 flex-wrap">

                    {[
                      { key: "all", label: "All" },
                      { key: "errors", label: "Errors only" },
                      { key: "warnings", label: "Warnings only" },
                    ].map((chip) => (
                      <button
                        key={chip.key}
                        onClick={() => setFilterType(chip.key as any)}
                        className={`px-3 py-1 text-xs font-medium rounded-full border transition-all duration-200
                          ${
                            filterType === chip.key
                              ? "bg-gray-900 text-white border-gray-900 shadow-sm"
                              : "bg-white text-gray-600 border-gray-200 hover:bg-gray-50 hover:border-gray-300"
                          }`}
                      >
                        {chip.label}
                      </button>
                    ))}

                  </div>

                </div>
              )}
              

   
                {fileErrors.length === 0 && fileWarnings.length === 0 ? (
                <div className="flex items-center gap-2 text-green-600 text-sm font-medium bg-green-50 border border-green-100 p-3 rounded-md">
                  <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                  No issues detected — file is clean
                </div>
              ) : filteredIssues.length === 0 ? (
                <div className="text-sm text-gray-500 bg-gray-50 border border-gray-100 p-3 rounded-md">
                  No matching issues found
                </div>
              ) : (
                <div className="space-y-2">

                  {filteredIssues.map((item, i) => (
                    <div
                      key={i}
                      className="flex gap-3 p-3 rounded-lg bg-white
                      hover:bg-gray-50 transition"
                    >

    
                      <span
                        className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border whitespace-nowrap self-start
                          ${
                            item.type === "error"
                              ? "bg-red-100 text-red-700 border-red-200"
                              : "bg-yellow-100 text-yellow-700 border-yellow-200"
                          }`}
                      >
                        {item.type === "error" ? "ERROR" : "WARN"}
                      </span>

            
                      <p className="text-sm text-gray-600 leading-relaxed">
                        {highlightText(item.message, search)}
                      </p>

                    </div>
                  ))}

                </div>
              )}
      

              </div>

 
              <div className="px-4 py-3 border-t border-gray-200 flex justify-end gap-2 bg-white">

                {/* DOWNLOAD */}
                <button
                  onClick={async () => {
                    try {
                      const encodedName = encodeURIComponent(fileName);
                      // const API_URL = await getApiUrl();
                     const res = await axios.get(
                      `${API_URL}/download_linelist/${encodedName}`,
                      { responseType: "blob" }
                    );

                    const url = window.URL.createObjectURL(new Blob([res.data]));

                    const link = document.createElement("a");
                    link.href = url;
                    link.download = "linelist.xlsx";

                    document.body.appendChild(link);
                    link.click();

                    window.URL.revokeObjectURL(url);
                    link.remove();
                    } catch (err) {
                      console.error(err);
                      toast.error("Failed to download linelist");
                    }
                  }}
                  className="bg-green-50 text-green-700 border border-green-100
                  hover:bg-green-100 px-4 py-2 text-sm font-medium rounded-md
                  flex items-center gap-2 transition"
                >
                  Download Linelist
                </button>

                {/* CLOSE */}
                <button
                  onClick={() => setModalFileIndex(null)}
                  className="bg-gray-50 text-gray-700 border border-gray-200
                  hover:bg-gray-100 px-4 py-2 text-sm font-medium rounded-md
                  transition"
                >
                  Close
                </button>

              </div>

            </div>
          </div>
        );
      })()}
    </div>
  );
}