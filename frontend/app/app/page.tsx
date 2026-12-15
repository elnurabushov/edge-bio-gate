"use client";
import { useState, useEffect } from "react";

export default function Home() {
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [loginUser, setLoginUser] = useState("");
  const [loginPass, setLoginPass] = useState("");
  const [loginError, setLoginError] = useState("");

  const [activeTab, setActiveTab] = useState("dashboard");
  const [users, setUsers] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [regions, setRegions] = useState<any[]>([]);
  const [admins, setAdmins] = useState<any[]>([]);
  const [stats, setStats] = useState({ users: 0, logs: 0 });
  

  const [auditLogs, setAuditLogs] = useState<any[]>([]);
  const [permAllRegions, setPermAllRegions] = useState(false);
  const [permManageUsers, setPermManageUsers] = useState(false);
  const [permDeleteData, setPermDeleteData] = useState(false);
  const [permExportExcel, setPermExportExcel] = useState(false);

  const [dashText, setDashText] = useState("");
  const [isEditingDashText, setIsEditingDashText] = useState(false);

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isEditMode, setIsEditMode] = useState(false);
  const [editingUserId, setEditingUserId] = useState<number | null>(null);
  const [enlargedImg, setEnlargedImg] = useState<string | null>(null);

  const [isAdminEditModalOpen, setIsAdminEditModalOpen] = useState(false);
  const [editingAdminId, setEditingAdminId] = useState<number | null>(null);

  const [search, setSearch] = useState("");
  const [userPage, setUserPage] = useState(1);
  const USERS_PER_PAGE = 25;
  const [logSearch, setLogSearch] = useState("");
  const [selectedRegionFilter, setSelectedRegionFilter] = useState("all");

  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [fatherName, setFatherName] = useState("");
  const [qrId, setQrId] = useState("");
  const [regionName, setRegionName] = useState("");
  const [file, setFile] = useState<any>(null);

  const [newAdminUser, setNewAdminUser] = useState("");
  const [newAdminPass, setNewAdminPass] = useState("");
  const [newAdminRole, setNewAdminRole] = useState("subadmin");
  const [newAdminRegion, setNewAdminRegion] = useState("");

  const [isPassModalOpen, setIsPassModalOpen] = useState(false);
  const [oldPass, setOldPass] = useState("");
  const [newPass, setNewPass] = useState("");
  const [confirmNewPass, setConfirmNewPass] = useState("");
  const [showPass, setShowPass] = useState(false);
  const [passError, setPassError] = useState("");

  const [ipRegions, setIpRegions] = useState<any[]>([]);
  const [newIpAddress, setNewIpAddress] = useState("");
  const [newIpRegion, setNewIpRegion] = useState("");
  const [newIpAllowAll, setNewIpAllowAll] = useState(false);
  const [newRegionName, setNewRegionName] = useState("");
  const [regionExcel, setRegionExcel] = useState<any>(null);
  const [regionXml, setRegionXml] = useState<any>(null);

  const [isSyncing, setIsSyncing] = useState(false);
  const [isSyncModalOpen, setIsSyncModalOpen] = useState(false);
  const [syncProgress, setSyncProgress] = useState<any>(null);
  const [autoSyncEnabled, setAutoSyncEnabled] = useState(false);
  const [autoSyncTime, setAutoSyncTime] = useState("04:00");
  const [autoSyncDays, setAutoSyncDays] = useState(1);

  const [diskMetrics, setDiskMetrics] = useState<any>(null);
  const [autoCleanupEnabled, setAutoCleanupEnabled] = useState(true);
  const [maxDiskPercent, setMaxDiskPercent] = useState(85);
  const [retentionDays, setRetentionDays] = useState(90);
  const [emailEnabled, setEmailEnabled] = useState(true);
  const [smtpServer, setSmtpServer] = useState("smtp.example.local");
  const [smtpPort, setSmtpPort] = useState(25);
  const [smtpUser, setSmtpUser] = useState("");
  const [smtpPass, setSmtpPass] = useState("");
  const [senderEmail, setSenderEmail] = useState("alerts@example.local");
  const [receiverEmails, setReceiverEmails] = useState("admin@example.local");
  const [alertThresholdPercent, setAlertThresholdPercent] = useState(80);
  const [lastCleanupInfo, setLastCleanupInfo] = useState("");
  const [isSendingTestMail, setIsSendingTestMail] = useState(false);

  const [newRegionId, setNewRegionId] = useState("");
  const [isRegionModalOpen, setIsRegionModalOpen] = useState(false);
  const [editRegionId, setEditRegionId] = useState<number | null>(null);
  const [editRegionNewId, setEditRegionNewId] = useState("");
  const [editRegionName, setEditRegionName] = useState("");

  const [isExcelModalOpen, setIsExcelModalOpen] = useState(false);
  const [excelStartDate, setExcelStartDate] = useState("");
  const [excelEndDate, setExcelEndDate] = useState("");
  const [excelSearch, setExcelSearch] = useState("");
  // YENİ ƏLAVƏ EDİLƏN AXTARIŞ STATE-LƏRİ
  const [adminSearch, setAdminSearch] = useState("");
  const [ipSearch, setIpSearch] = useState("");
  const [regionSearch, setRegionSearch] = useState("");
  // YENİ ƏLAVƏ EDİLƏN
  const [auditSearch, setAuditSearch] = useState("");
  const [isAuditExcelModalOpen, setIsAuditExcelModalOpen] = useState(false);
  const [auditExcelStartDate, setAuditExcelStartDate] = useState("");
  const [auditExcelEndDate, setAuditExcelEndDate] = useState("");
  const [auditExcelSearch, setAuditExcelSearch] = useState("");

  const [isCleanupModalOpen, setIsCleanupModalOpen] = useState(false);
  const [cleanupStartDate, setCleanupStartDate] = useState("");
  const [cleanupEndDate, setCleanupEndDate] = useState("");

  const API_URL = "/api";

  useEffect(() => {
    const savedUser = localStorage.getItem("face_admin");
    if(savedUser) setCurrentUser(JSON.parse(savedUser));
  }, []);

  useEffect(() => {
    if(currentUser) {
      fetchData();
      const interval = setInterval(fetchData, 3000);
      return () => clearInterval(interval);
    }
  }, [currentUser, isEditingDashText]);

  const handleLogin = async (e: any) => {
    e.preventDefault(); setLoginError("");
    const formData = new FormData(); formData.append("username", loginUser); formData.append("password", loginPass);
    try {
      const res = await fetch(`${API_URL}/login`, { method: "POST", body: formData });
      const data = await res.json();
      if(data.status === "success") {
        setCurrentUser(data.user); 
        localStorage.setItem("face_admin", JSON.stringify(data.user));
        localStorage.setItem("face_token", data.token);
      } else { setLoginError(data.detail || "Giriş qadağandır!"); }
    } catch(err) { setLoginError("Serverə qoşulmaq mümkün olmadı!"); }
  };

  const handleLogout = () => {
    setCurrentUser(null); 
    localStorage.removeItem("face_admin");
    localStorage.removeItem("face_token");
    setLoginUser(""); setLoginPass(""); setActiveTab("dashboard");
  };

  // --- YENİ ƏLAVƏ: 15 Dəqiqə Hərəkətsizlikdən Sonra Avtomatik Çıxış ---
  useEffect(() => {
    if (!currentUser) return;

    let timeoutId: any;
    const resetTimer = () => {
      clearTimeout(timeoutId);
      // 15 dəqiqə (900000 millisaniyə) hərəkətsizlik olduqda çıxış et
      timeoutId = setTimeout(() => {
        handleLogout();
        alert("Təhlükəsizlik səbəbindən (15 dəqiqə hərəkətsizlik) sistemdən avtomatik çıxış edildi.");
      }, 900000); 
    };

    window.addEventListener("mousemove", resetTimer);
    window.addEventListener("keydown", resetTimer);
    window.addEventListener("click", resetTimer);
    window.addEventListener("scroll", resetTimer);

    resetTimer();

    return () => {
      clearTimeout(timeoutId);
      window.removeEventListener("mousemove", resetTimer);
      window.removeEventListener("keydown", resetTimer);
      window.removeEventListener("click", resetTimer);
      window.removeEventListener("scroll", resetTimer);
    };
  }, [currentUser]);
  // -------------------------------------------------------------------

  const getAuthHeaders = (): Record<string, string> => {
      const token = localStorage.getItem("face_token");
      const headers: Record<string, string> = {};
      if (token) {
          headers["Authorization"] = `Bearer ${token}`;
      }
      return headers;
  };

  const handleChangePassword = async (e: any) => {
      e.preventDefault(); setPassError("");
      if (newPass !== confirmNewPass) {
          setPassError("Yeni parollar uyğun gəlmir!");
          return;
      }
      const formData = new FormData();
      formData.append("old_password", oldPass); formData.append("new_password", newPass);
      const res = await fetch(`${API_URL}/admins/${currentUser.id}/password`, { 
          method: "PUT", 
          body: formData,
          headers: getAuthHeaders() 
      });
      const data = await res.json();
      if(res.ok) {
          alert("Parolunuz uğurla dəyişdirildi! Yenidən daxil olun.");
          setIsPassModalOpen(false); setOldPass(""); setNewPass(""); setConfirmNewPass(""); setShowPass(false); handleLogout();
      } else { setPassError(data.detail || "Xəta baş verdi!"); }
  };

  const fetchData = async () => {
    try {
      const headers = getAuthHeaders();
      const [uRes, lRes, rRes, sRes, dRes] = await Promise.all([
        fetch(`${API_URL}/users`, { headers }), 
        fetch(`${API_URL}/logs`, { headers }),
        fetch(`${API_URL}/regions`, { headers }), 
        fetch(`${API_URL}/stats`, { headers }), 
        fetch(`${API_URL}/settings/dashboard`, { headers })
      ]);
      
      if (uRes.ok) setUsers(await uRes.json()); 
      if (lRes.ok) setLogs(await lRes.json());
      if (rRes.ok) setRegions(await rRes.json()); 
      if (sRes.ok) setStats(await sRes.json());
      if (!isEditingDashText && dRes.ok) { const dashData = await dRes.json(); setDashText(dashData.dashboard_text); }
      
      if(currentUser?.role === 'superadmin') {
          const aRes = await fetch(`${API_URL}/admins`, { headers });
          if (aRes.ok) setAdmins(await aRes.json());
          
          const ipRes = await fetch(`${API_URL}/ip_regions`, { headers });
          if (ipRes.ok) setIpRegions(await ipRes.json());
          
          const auditRes = await fetch(`${API_URL}/audit_logs`, { headers });
          if (auditRes.ok) {
              setAuditLogs(await auditRes.json());
          } else if (auditRes.status === 401) {
              handleLogout(); 
          }

          const syncRes = await fetch(`${API_URL}/sync/status`, { headers });
          if (syncRes.ok) {
              const sData = await syncRes.json();
              setSyncProgress(sData.progress);
              setIsSyncing(sData.progress?.is_running || false);
              if (!(window as any).syncCfgInit && sData.config) {
                  (window as any).syncCfgInit = true;
                  setAutoSyncEnabled(sData.config.enabled);
                  setAutoSyncTime(sData.config.time || "04:00");
                  setAutoSyncDays(sData.config.interval_days || 1);
              }
          }

          const stRes = await fetch(`${API_URL}/storage/status`, { headers });
          if (stRes.ok) {
              const stData = await stRes.json();
              setDiskMetrics(stData.metrics);
              setLastCleanupInfo(stData.config?.last_cleanup_info || "");
              if (!(window as any).storageCfgInit && stData.config) {
                  (window as any).storageCfgInit = true;
                  setAutoCleanupEnabled(stData.config.auto_cleanup_enabled);
                  setMaxDiskPercent(stData.config.max_disk_percent || 85);
                  setRetentionDays(stData.config.retention_days || 90);
                  setEmailEnabled(stData.config.email_enabled);
                  setSmtpServer(stData.config.smtp_server || "smtp.example.local");
                  setSmtpPort(stData.config.smtp_port || 25);
                  setSmtpUser(stData.config.smtp_user || "");
                  setSmtpPass(stData.config.smtp_pass || "");
                  setSenderEmail(stData.config.sender_email || "alerts@example.local");
                  setReceiverEmails(stData.config.receiver_emails || "admin@example.local");
                  setAlertThresholdPercent(stData.config.alert_threshold_percent || 80);
              }
          }
      }
    } catch (err) {}
  };

  const handleRegisterOrEdit = async (e: any) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append("first_name", firstName); formData.append("last_name", lastName);
    formData.append("father_name", fatherName); formData.append("qr_id", qrId);
    const finalRegion = currentUser?.role === 'superadmin' ? regionName : (currentUser?.region_name || "");
    formData.append("region_name", finalRegion); 
    if (file) formData.append("file", file);

    const headers = getAuthHeaders();
    if (isEditMode && editingUserId) await fetch(`${API_URL}/users/${editingUserId}`, { method: "PUT", body: formData, headers });
    else await fetch(`${API_URL}/register`, { method: "POST", body: formData, headers });
    closeModal(); fetchData();
  };

  const handleCreateAdmin = async (e: any) => {
      e.preventDefault();
      const formData = new FormData();
      formData.append("username", newAdminUser); formData.append("password", newAdminPass);
      formData.append("role", newAdminRole); 
      formData.append("region_name", newAdminRole === 'superadmin' ? "" : newAdminRegion);
      formData.append("creator_id", currentUser.id);
      
      if (newAdminRole === 'manual') {
          const perms = {
              view_all_regions: permAllRegions,
              manage_users: permManageUsers,
              delete_data: permDeleteData,
              export_excel: permExportExcel
          };
          formData.append("permissions", JSON.stringify(perms));
      }

      const res = await fetch(`${API_URL}/admins`, { method: "POST", body: formData, headers: getAuthHeaders() });
      if(res.ok) {
          setNewAdminUser(""); setNewAdminPass(""); setNewAdminRegion(""); 
          setPermAllRegions(false); setPermManageUsers(false); setPermDeleteData(false); setPermExportExcel(false);
          fetchData(); alert("Admin uğurla yaradıldı!");
      } else { 
          const data = await res.json();
          alert(data.detail || "Xəta baş verdi!"); 
      }
  };

  const deleteAdmin = async (id: any) => {
      if(confirm("Bu admini silmək istədiyinizə əminsiniz?")) { 
          await fetch(`${API_URL}/admins/${id}`, { method: "DELETE", headers: getAuthHeaders() }); 
          fetchData(); 
      }
  };

  const handleCreateIpRegion = async (e: any) => {
      e.preventDefault();
      const formData = new FormData();
      formData.append("ip_address", newIpAddress);
      formData.append("region_id", newIpRegion);
      formData.append("allow_all_regions", String(newIpAllowAll));
      const res = await fetch(`${API_URL}/ip_regions`, { method: "POST", body: formData, headers: getAuthHeaders() });
      if(res.ok) {
          setNewIpAddress(""); setNewIpRegion(""); setNewIpAllowAll(false); fetchData(); alert("İP Bağlantısı Uğurla Əlavə Edildi!");
      } else { alert("Xəta! Bu İP artıq mövcud ola bilər."); }
  };

  const toggleIpAllRegions = async (id: number, currentVal: boolean) => {
      const formData = new FormData();
      formData.append("allow_all", String(!currentVal));
      await fetch(`${API_URL}/ip_regions/${id}/toggle_all`, { method: "PUT", body: formData, headers: getAuthHeaders() });
      fetchData();
  };

  const updateIpRegion = async (id: number, regionId: string) => {
      if (!regionId) return;
      const formData = new FormData();
      formData.append("region_id", regionId);
      const res = await fetch(`${API_URL}/ip_regions/${id}/region`, { method: "PUT", body: formData, headers: getAuthHeaders() });
      if (res.ok) fetchData();
  };

  const deleteIpRegion = async (id: any) => {
      if(confirm("Bu İP bağlantısını silmək istədiyinizə əminsiniz?")) {
          await fetch(`${API_URL}/ip_regions/${id}`, { method: "DELETE", headers: getAuthHeaders() }); 
          fetchData();
      }
  };

  const handleCreateRegion = async (e: any) => {
      e.preventDefault();
      const formData = new FormData(); 
      formData.append("name", newRegionName);
      if(newRegionId) formData.append("region_id", newRegionId);
      
      const res = await fetch(`${API_URL}/regions`, { method: "POST", body: formData, headers: getAuthHeaders() });
      if(!res.ok) {
          const data = await res.json();
          alert(data.detail || "Xəta");
      } else {
          setNewRegionName(""); setNewRegionId(""); fetchData();
      }
  };

  const handleUploadRegionExcel = async (e: any) => {
      e.preventDefault();
      if (!regionExcel) return alert("Zəhmət olmasa Excel faylını seçin!");
      const formData = new FormData();
      formData.append("file", regionExcel);
      const res = await fetch(`${API_URL}/regions/excel`, { method: "POST", body: formData, headers: getAuthHeaders() });
      const data = await res.json();
      if(res.ok) {
          alert(data.message);
          setRegionExcel(null);
          fetchData();
      } else {
          alert(data.detail || "Xəta baş verdi!");
      }
  };

  const deleteRegion = async (id: any) => {
      if(confirm("Zonanı silmək istədiyinizə əminsiniz?")) {
          const res = await fetch(`${API_URL}/regions/${id}`, { method: "DELETE", headers: getAuthHeaders() });
          if (!res.ok) {
              const data = await res.json();
              alert(data.detail);
          }
          fetchData();
      }
  };

  const deleteAllRegions = async () => {
      if(confirm("DİQQƏT! Bütün mövcud zonalar toplu şəkildə silinəcək (istifadəçilər və loqlar silinməyəcək). Davam edilsin?")) {
          const res = await fetch(`${API_URL}/regions/all`, { method: "DELETE", headers: getAuthHeaders() });
          const data = await res.json();
          alert(data.message || data.detail);
          fetchData();
      }
  };

  const handleUploadRegionXml = async (e: any) => {
      e.preventDefault();
      if (!regionXml) return alert("Zəhmət olmasa XML faylını seçin!");
      const formData = new FormData();
      formData.append("file", regionXml);
      const res = await fetch(`${API_URL}/regions/xml`, { method: "POST", body: formData, headers: getAuthHeaders() });
      const data = await res.json();
      if(res.ok) {
          alert(data.message);
          setRegionXml(null);
          fetchData();
      } else {
          alert(data.detail || "Xəta baş verdi!");
      }
  };

  const openRegionEditModal = (r: any) => {
      setEditRegionId(r.id);
      setEditRegionNewId(r.id.toString());
      setEditRegionName(r.name);
      setIsRegionModalOpen(true);
  };

  const handleEditRegion = async (e: any) => {
      e.preventDefault();
      const formData = new FormData();
      formData.append("name", editRegionName);
      formData.append("new_id", editRegionNewId);
      
      const res = await fetch(`${API_URL}/regions/${editRegionId}`, { method: "PUT", body: formData, headers: getAuthHeaders() });
      if(res.ok) {
          setIsRegionModalOpen(false); fetchData(); alert("Zona uğurla redaktə edildi!");
      } else {
          const data = await res.json(); alert(data.detail || "Xəta baş verdi!");
      }
  };

  const openEditModal = (u: any) => {
      setFirstName(u.first_name); setLastName(u.last_name); setFatherName(u.father_name || "");
      setQrId(u.qr_id || ""); setRegionName(u.region_name || "");
      setIsEditMode(true); setEditingUserId(u.id); setIsModalOpen(true);
  };

  const closeModal = () => {
      setIsModalOpen(false); setIsEditMode(false); setEditingUserId(null); setFile(null);
      setFirstName(""); setLastName(""); setFatherName(""); setQrId(""); setRegionName("");
  };

  const deleteUser = async (id: any) => {
    if(confirm("Bu istifadəçini silmək istədiyinizə əminsiniz?")) { 
        await fetch(`${API_URL}/users/${id}`, { method: "DELETE", headers: getAuthHeaders() }); 
        fetchData(); 
    }
  };
  
  const startSyncProcess = async (reset: boolean = false) => {
      setIsSyncing(true);
      try {
          await fetch(`${API_URL}/sync/inspectors?reset=${reset}`, { method: "POST", headers: getAuthHeaders() });
          fetchData();
      } catch(e) {
          alert("Serverlə əlaqə xətası!");
      }
  };

  const saveAutoSyncConfig = async () => {
      const formData = new FormData();
      formData.append("enabled", String(autoSyncEnabled));
      formData.append("sync_time", autoSyncTime);
      formData.append("interval_days", String(autoSyncDays));
      const res = await fetch(`${API_URL}/sync/config`, { method: "POST", body: formData, headers: getAuthHeaders() });
      if (res.ok) alert("Avtomatik sinxronizasiya cədvəli yadda saxlanıldı!");
  };

  const saveStorageAndEmailConfig = async (e: any) => {
      e.preventDefault();
      const formData = new FormData();
      formData.append("auto_cleanup_enabled", String(autoCleanupEnabled));
      formData.append("max_disk_percent", String(maxDiskPercent));
      formData.append("retention_days", String(retentionDays));
      formData.append("email_enabled", String(emailEnabled));
      formData.append("smtp_server", smtpServer);
      formData.append("smtp_port", String(smtpPort));
      formData.append("smtp_user", smtpUser);
      formData.append("smtp_pass", smtpPass);
      formData.append("sender_email", senderEmail);
      formData.append("receiver_emails", receiverEmails);
      formData.append("alert_threshold_percent", String(alertThresholdPercent));
      const res = await fetch(`${API_URL}/storage/config`, { method: "POST", body: formData, headers: getAuthHeaders() });
      if (res.ok) {
          alert("Yaddaş və E-poçt tənzimləmələri uğurla yadda saxlanıldı!");
          fetchData();
      } else {
          alert("Xəta baş verdi!");
      }
  };

  const handleSendTestEmail = async () => {
      setIsSendingTestMail(true);
      try {
          const res = await fetch(`${API_URL}/storage/test_email`, { method: "POST", headers: getAuthHeaders() });
          const data = await res.json();
          if (res.ok) alert(data.message);
          else alert(data.detail || "Email göndərilə bilmədi! Əvvəlcə tənzimləmələri Yadda Saxla düyməsi ilə saxlayın.");
      } catch (e) {
          alert("Serverlə əlaqə xətası!");
      } finally {
          setIsSendingTestMail(false);
      }
  };

  const saveDashText = async () => {
      const formData = new FormData(); formData.append("text", dashText);
      await fetch(`${API_URL}/settings/dashboard`, { method: "POST", body: formData, headers: getAuthHeaders() });
      setIsEditingDashText(false);
  };

  const downloadExcel = () => {
      const token = localStorage.getItem("face_token"); // BU SƏTRİ ƏLAVƏ EDİN
      let url = `${API_URL}/export/logs?token=${token}&`; // BU SƏTRİ DƏYİŞİN (sonunda & var)
      if (excelStartDate) url += `start_date=${excelStartDate}&`;
      if (excelEndDate) url += `end_date=${excelEndDate}&`;
      if (excelSearch) url += `search=${excelSearch}&`;
      window.open(url, "_blank");
      setIsExcelModalOpen(false);
      setExcelStartDate(""); setExcelEndDate(""); setExcelSearch("");
  };

  const downloadAuditExcel = () => {
      const token = localStorage.getItem("face_token");
      let url = `${API_URL}/export/audit_logs?token=${token}&`;
      if (auditExcelStartDate) url += `start_date=${auditExcelStartDate}&`;
      if (auditExcelEndDate) url += `end_date=${auditExcelEndDate}&`;
      if (auditExcelSearch) url += `search=${auditExcelSearch}&`;
      window.open(url, "_blank");
      setIsAuditExcelModalOpen(false);
      setAuditExcelStartDate(""); setAuditExcelEndDate(""); setAuditExcelSearch("");
  };

  const executeCleanup = async () => {
      if (!cleanupStartDate && !cleanupEndDate) {
          if(!confirm("DİQQƏT: Heç bir tarix seçmədiniz! Bu əməliyyat BÜTÜN qeydləri və fiziki şəkilləri birdəfəlik siləcək. Əminsiniz?")) return;
      } else {
          if(!confirm("Seçdiyiniz tarix aralığındakı bütün loqlar və fiziki şəkillər serverdən tamamilə silinəcək. Davam edilsin?")) return;
      }
      
      let url = `${API_URL}/cleanup/logs?`;
      if (cleanupStartDate) url += `start_date=${cleanupStartDate}&`;
      if (cleanupEndDate) url += `end_date=${cleanupEndDate}`;
      
      const res = await fetch(url, { method: "DELETE", headers: getAuthHeaders() });
      const data = await res.json();
      alert(data.message);
      setIsCleanupModalOpen(false);
      setCleanupStartDate(""); setCleanupEndDate("");
      fetchData();
  };

  const openAdminEditModal = (a: any) => {
      setEditingAdminId(a.id);
      setNewAdminRole(a.role);
      setNewAdminRegion(a.region_name || "");
      if (a.role === 'manual' && a.permissions) {
          try {
              const p = typeof a.permissions === 'string' ? JSON.parse(a.permissions) : a.permissions;
              setPermAllRegions(p.view_all_regions || false);
              setPermManageUsers(p.manage_users || false);
              setPermDeleteData(p.delete_data || false);
              setPermExportExcel(p.export_excel || false);
          } catch(e) {}
      } else {
          setPermAllRegions(false); setPermManageUsers(false); setPermDeleteData(false); setPermExportExcel(false);
      }
      setIsAdminEditModalOpen(true);
  };

  const handleEditAdmin = async (e: any) => {
      e.preventDefault();
      const formData = new FormData();
      formData.append("role", newAdminRole);
      formData.append("region_name", newAdminRole === 'superadmin' ? "" : newAdminRegion);
      if (newAdminRole === 'manual') {
          const perms = { view_all_regions: permAllRegions, manage_users: permManageUsers, delete_data: permDeleteData, export_excel: permExportExcel };
          formData.append("permissions", JSON.stringify(perms));
      }
      const res = await fetch(`${API_URL}/admins/${editingAdminId}`, { method: "PUT", body: formData, headers: getAuthHeaders() });
      if(res.ok) {
          setIsAdminEditModalOpen(false); fetchData(); alert("Admin məlumatları uğurla yeniləndi!");
      } else { alert("Xəta baş verdi!"); }
  };

  const filteredUsers = users.filter((u: any) => {
    const matchesSearch = (u.first_name + " " + u.last_name + " " + (u.qr_id || "")).toLocaleLowerCase("az").includes(search.toLocaleLowerCase("az"));
    const matchesRegionSelect = selectedRegionFilter === "all" || u.region_name === selectedRegionFilter;
    const canViewAll = currentUser?.role === 'superadmin' || (currentUser?.role === 'manual' && currentUser?.permissions?.view_all_regions);
    const matchesAdminRole = canViewAll ? true : u.region_name === currentUser?.region_name;
    return matchesSearch && matchesRegionSelect && matchesAdminRole;
  });

 const filteredLogs = logs.filter((l: any) => {
    const canViewAll = currentUser?.role === 'superadmin' || (currentUser?.role === 'manual' && currentUser?.permissions?.view_all_regions);
    const matchesRegion = canViewAll ? true : l.region_name === currentUser?.region_name;
    const searchString = `${l.first_name || ""} ${l.last_name || ""} ${l.qr_id || ""} ${l.cargo_barcode || ""} ${l.status || ""}`.toLocaleLowerCase("az");
    const matchesSearch = searchString.includes(logSearch.toLocaleLowerCase("az"));
    return matchesRegion && matchesSearch;
  });

  const displayStats = {
      users: currentUser?.role === 'superadmin' ? stats.users : filteredUsers.length,
      logs: currentUser?.role === 'superadmin' ? stats.logs : filteredLogs.length,
      regions: currentUser?.role === 'superadmin' ? regions.length : 1
  };

  if (!currentUser) {
    return (
      <div className="min-h-screen bg-[#0f172a] flex items-center justify-center font-sans">
        <div className="bg-[#1e293b] p-10 rounded-2xl border border-slate-700 shadow-2xl w-[400px]">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-black text-blue-400 mb-2">Sistemə Giriş</h1>
            <p className="text-slate-400 text-sm">Ağıllı Keçid Sistemi</p>
          </div>
          <form onSubmit={handleLogin} className="flex flex-col gap-5">
            <input type="text" placeholder="İstifadəçi adı" required value={loginUser} onChange={e => setLoginUser(e.target.value)} className="bg-slate-900 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-blue-500" />
            <input type="password" placeholder="Parol" required value={loginPass} onChange={e => setLoginPass(e.target.value)} className="bg-slate-900 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-blue-500" />
            {loginError && <p className="text-red-500 text-sm text-center font-bold">{loginError}</p>}
            <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded-lg shadow-lg mt-2">Daxil Ol</button>
          </form>
        </div>
        <div className="fixed bottom-1 right-1 opacity-10 text-[6px] text-slate-500 pointer-events-none select-none">Created by EA103</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0f172a] text-slate-300 p-8 font-sans">
      <div className="flex justify-between items-center mb-8">
        <div>
            <h1 className="text-4xl font-black text-blue-400">Ağıllı Keçid Sistemi İdarəetmə Paneli</h1>
            <p className="text-emerald-400 font-bold mt-1">Xoş gəldiniz, {currentUser.username} <span className="text-slate-500 font-normal">({(currentUser.role === 'superadmin' || (currentUser.role === 'manual' && currentUser?.permissions?.view_all_regions)) ? 'Bütün Regionlar' : (currentUser.region_name || 'Təyin Edilməyib')})</span></p>
        </div>
        <div className="flex gap-4 items-center">
          {(currentUser.role !== 'manual' || currentUser?.permissions?.manage_users) && (
              <button onClick={() => { closeModal(); setIsModalOpen(true); }} className="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded font-bold shadow-lg">Yeni İstifadəçi</button>
          )}
          <button onClick={() => setIsPassModalOpen(true)} className="bg-slate-700 hover:bg-slate-600 text-white px-4 py-2 rounded font-bold border border-slate-600">Parolu Dəyiş</button>
          <button onClick={handleLogout} className="bg-red-900/50 hover:bg-red-800 text-red-200 px-4 py-2 rounded font-bold border border-red-800">Çıxış</button>
        </div>
      </div>

      <div className="flex gap-4 border-b border-slate-700 pb-4 mb-6">
        <button onClick={() => setActiveTab("dashboard")} className={`px-4 py-2 rounded font-bold transition-all ${activeTab === 'dashboard' ? 'bg-indigo-600 text-white shadow-lg' : 'bg-slate-800 hover:bg-slate-700 text-slate-400'}`}>Dashboard</button>
        <button onClick={() => setActiveTab("logs")} className={`px-4 py-2 rounded font-bold transition-all ${activeTab === 'logs' ? 'bg-blue-600 text-white shadow-lg' : 'bg-slate-800 hover:bg-slate-700 text-slate-400'}`}>Canlı İzləmə</button>
        <button onClick={() => setActiveTab("users")} className={`px-4 py-2 rounded font-bold transition-all ${activeTab === 'users' ? 'bg-emerald-600 text-white shadow-lg' : 'bg-slate-800 hover:bg-slate-700 text-slate-400'}`}>İstifadəçilər Bazası</button>
        {currentUser.role === 'superadmin' && (
            <button onClick={() => setActiveTab("admins")} className={`px-4 py-2 rounded font-bold transition-all ${activeTab === 'admins' ? 'bg-rose-600 text-white shadow-lg' : 'bg-slate-800 hover:bg-slate-700 text-slate-400'}`}>Admin Tənzimləmələri</button>
        )}
      </div>

      {activeTab === "dashboard" && (
        <div className="flex flex-col gap-6">
            <div className="grid grid-cols-3 gap-6">
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl flex flex-col items-center justify-center h-40">
                    <h3 className="text-slate-400 font-bold mb-2">Ümumi İstifadəçi</h3>
                    <p className="text-6xl font-black text-emerald-400">{displayStats.users}</p>
                </div>
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl flex flex-col items-center justify-center h-40">
                    <h3 className="text-slate-400 font-bold mb-2">{currentUser.role === 'superadmin' ? 'Bölgələr / Regionlar' : 'Sizin Regionunuz'}</h3>
                    <p className="text-6xl font-black text-blue-400">{displayStats.regions}</p>
                </div>
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl flex flex-col items-center justify-center h-40">
                    <h3 className="text-slate-400 font-bold mb-2">Son Keçidlər (Loq)</h3>
                    <p className="text-6xl font-black text-purple-400">{displayStats.logs}</p>
                </div>
            </div>

            <div className="grid grid-cols-2 gap-6">
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl">
                    <h3 className="text-white font-bold mb-4 flex items-center gap-2">Son Keçən Şəxslər (Canlı Vizual)</h3>
                    {/* YENİ DİZAYN DƏYİŞİKLİYİ: Şəkillər çərçivədə tam yerləşir və pəncərə ölçüsünə uyğunlaşır */}
                    <div className="flex gap-3 flex-wrap h-full max-h-[300px] overflow-y-auto custom-scrollbar pr-2 pb-2 content-start">
                        {filteredLogs.filter((l: any) => l.image_url).slice(0, 100).map((l: any, i: number) => (
                            <img key={i} src={`${API_URL}${l.image_url}`} onClick={() => setEnlargedImg(`${API_URL}${l.image_url}`)} 
                                 className="w-16 h-16 object-cover rounded-full border-2 border-emerald-500 cursor-pointer hover:scale-110 transition-transform shadow-lg" title={`${l.first_name || 'Adsız'} - ${l.time}`} />
                        ))}
                        {filteredLogs.filter((l: any) => l.image_url).length === 0 && <p className="text-slate-500 text-sm">Hələ ki keçid şəkli yoxdur.</p>}
                    </div>
                </div>
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl relative group">
                    <div className="flex justify-between items-center mb-4">
                        <h3 className="text-white font-bold flex items-center gap-2">Sistem Məlumatı və Təlimatlar</h3>
                        {currentUser.role === 'superadmin' && (
                            !isEditingDashText ? (
                                <button onClick={() => setIsEditingDashText(true)} className="text-xs bg-slate-700 hover:bg-slate-600 px-3 py-1 rounded text-white opacity-0 group-hover:opacity-100 transition-opacity">Redaktə et</button>
                            ) : (
                                <button onClick={saveDashText} className="text-xs bg-emerald-600 hover:bg-emerald-500 px-3 py-1 rounded text-white font-bold shadow-lg">Yadda Saxla</button>
                            )
                        )}
                    </div>
                    {!isEditingDashText ? (
                        <p className="text-slate-400 text-sm whitespace-pre-wrap leading-relaxed">{dashText}</p>
                    ) : (
                        <textarea className="w-full h-32 bg-slate-900 border border-slate-600 rounded p-3 text-sm text-white focus:outline-none focus:border-blue-500" 
                                  value={dashText} onChange={(e) => setDashText(e.target.value)} />
                    )}
                </div>
            </div>
        </div>
      )}

      {activeTab === "admins" && currentUser.role === 'superadmin' && (
        <div className="flex flex-col gap-6">
            {/* ADMINLƏR BLOKU - Yarıyarıya bölgü */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                    <h3 className="text-xl font-bold text-white mb-2">Yeni Admin Yarat</h3>
                    <div className="bg-blue-900/30 border border-blue-800 rounded p-3 mb-4 text-xs text-blue-200">
                        <strong>Kibertəhlükəsizlik Parol Siyasəti:</strong><br/>
                        - Ən az <strong>8 simvol</strong> uzunluğunda<br/>
                        - Ən az <strong>1 böyük</strong> və <strong>1 kiçik</strong> hərf<br/>
                        - Ən az <strong>1 rəqəm</strong> və <strong>xüsusi simvol</strong> (!@#$ və s.)<br/>
                        - Login (istifadəçi adı) parolun içində ola bilməz.
                    </div>
                    <form onSubmit={handleCreateAdmin} className="flex flex-col gap-4">
                        <input type="text" required placeholder="İstifadəçi adı (Login)" value={newAdminUser} onChange={e=>setNewAdminUser(e.target.value)} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                        <input type="password" required placeholder="Parol" value={newAdminPass} onChange={e=>setNewAdminPass(e.target.value)} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                        <select className="bg-slate-900 border border-slate-700 rounded p-3 text-sm text-slate-300 focus:border-blue-500 outline-none" value={newAdminRole} onChange={e=>setNewAdminRole(e.target.value)}>
                            <option value="subadmin">Region Admini (Məhdud)</option>
                            <option value="superadmin">SuperAdmin (Tam İcazə)</option>
                            <option value="manual">Manual (Xüsusi İcazələr)</option>
                        </select>
                        {newAdminRole === 'manual' && (
                            <div className="flex flex-col gap-2 p-3 bg-slate-800 rounded border border-slate-600 mt-2">
                                <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={permAllRegions} onChange={e => setPermAllRegions(e.target.checked)} /> Bütün Regionları Görə Bilsin</label>
                                <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={permManageUsers} onChange={e => setPermManageUsers(e.target.checked)} /> İstifadəçi Yarat / Redaktə Et</label>
                                <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={permExportExcel} onChange={e => setPermExportExcel(e.target.checked)} /> Excel Yükləyə Bilsin</label>
                                <label className="flex items-center gap-2 text-sm text-rose-400 font-bold"><input type="checkbox" checked={permDeleteData} onChange={e => setPermDeleteData(e.target.checked)} /> Məlumat Silə Bilsin (Təhlükəli)</label>
                            </div>
                        )}
                        {(newAdminRole === 'subadmin' || (newAdminRole === 'manual' && !permAllRegions)) && (
                            <select required value={newAdminRegion} onChange={e=>setNewAdminRegion(e.target.value)} className="bg-slate-900 border border-emerald-700/50 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white w-full">
                                <option value="">İdarə edəcəyi Regionu seçin...</option>
                                {regions.map(r => <option key={r.id} value={r.name}>{r.name}</option>)}
                            </select>
                        )}
                        <button type="submit" className="bg-rose-600 hover:bg-rose-500 text-white font-bold py-3 rounded mt-2 shadow-lg">Yarat</button>
                    </form>
                </div>
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                    <div className="flex justify-between items-center mb-4 gap-4">
                        <h3 className="text-xl font-bold text-white whitespace-nowrap">Mövcud Adminlər</h3>
                        <input type="text" placeholder="Admin axtar..." className="bg-slate-900 border border-slate-700 rounded px-3 py-1.5 focus:border-blue-500 outline-none text-sm text-white w-full max-w-xs" onChange={(e) => setAdminSearch(e.target.value)} />
                    </div>
                    <div className="max-h-[400px] overflow-y-auto custom-scrollbar pr-2">
                        <table className="w-full text-left text-sm">
                          <thead>
                            <tr className="border-b border-slate-700 text-slate-400 uppercase text-xs sticky top-0 bg-[#1e293b] z-10">
                              <th className="py-3 w-12 text-slate-500">#</th><th className="py-3">Login</th><th>Rol</th><th>İdarə etdiyi Region</th><th className="text-right">Sil</th>
                            </tr>
                          </thead>
                          <tbody>
                            {admins.filter(a => a.username.toLowerCase().includes(adminSearch.toLowerCase())).map((a: any, i: number) => (
                              <tr key={a.id} className="border-b border-slate-700/50 hover:bg-slate-800/50">
                                <td className="py-3 text-slate-500 font-bold">{i + 1}</td>
                                <td className="py-3 font-bold text-white">{a.username}</td>
                                <td>{a.role === 'superadmin' ? <span className="text-rose-400 font-bold">SuperAdmin</span> : a.role === 'manual' ? <span className="text-purple-400 font-bold">Manual (Xüsusi)</span> : <span className="text-blue-400 font-bold">Region Admin</span>}</td>
                                <td className="text-emerald-400">{(a.role === 'superadmin' || (a.role === 'manual' && a.permissions?.view_all_regions)) ? "Bütün Regionlar" : (a.region_name || "---")}</td>
                                <td className="text-right flex gap-2 justify-end py-2">
                                  {a.username !== currentUser.username && a.username !== 'admin' && (
                                      <>
                                        <button onClick={() => openAdminEditModal(a)} className="bg-yellow-600/20 text-yellow-500 px-3 py-1.5 rounded text-xs hover:bg-yellow-600/40 font-bold">Redaktə</button>
                                        <button onClick={() => deleteAdmin(a.id)} className="bg-red-600/20 text-red-500 px-3 py-1.5 rounded text-xs hover:bg-red-600/40 font-bold">Sil</button>
                                      </>                               
                                  )}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                    </div>
                </div>
            </div>

            {/* İP BAĞLANTILARI BLOKU - Yarıyarıya bölgü */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                    <h3 className="text-xl font-bold text-white mb-4">Yeni İP Bağlantısı</h3>
                    <form onSubmit={handleCreateIpRegion} className="flex flex-col gap-4">
                        <input type="text" required placeholder="İP Adres (Məs: 192.168.1.50)" value={newIpAddress} onChange={e=>setNewIpAddress(e.target.value)} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                        <select required className="bg-slate-900 border border-slate-700 rounded p-3 text-sm text-slate-300 focus:border-blue-500 outline-none w-full" value={newIpRegion} onChange={e=>setNewIpRegion(e.target.value)}>
                            <option value="">Region Seçin...</option>
                            {regions.map(r => <option key={r.id} value={r.id}>{r.name}</option>)}
                        </select>
                        <label className="flex items-center gap-2 text-sm text-amber-400 font-bold bg-slate-900/60 p-3 rounded border border-amber-700/40 cursor-pointer">
                            <input type="checkbox" checked={newIpAllowAll} onChange={e => setNewIpAllowAll(e.target.checked)} className="w-4 h-4" />
                            Test Rejimi (Bu İP bütün regionların işçilərini tanıya bilsin)
                        </label>
                        <button type="submit" className="bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-3 rounded mt-2 shadow-lg">Əlavə Et</button>
                    </form>
                </div>
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                    <div className="flex justify-between items-center mb-4 gap-4">
                        <h3 className="text-xl font-bold text-white whitespace-nowrap">Mövcud İP - Region</h3>
                        <input type="text" placeholder="İP və ya Region axtar..." className="bg-slate-900 border border-slate-700 rounded px-3 py-1.5 focus:border-blue-500 outline-none text-sm text-white w-full max-w-xs" onChange={(e) => setIpSearch(e.target.value)} />
                    </div>
                    <div className="max-h-[300px] overflow-y-auto custom-scrollbar pr-2">
                        <table className="w-full text-left text-sm">
                            <thead>
                                <tr className="border-b border-slate-700 text-slate-400 uppercase text-xs sticky top-0 bg-[#1e293b] z-10">
                                    <th className="py-3 w-12 text-slate-500">#</th><th className="py-3">Cihaz İP Adresi</th><th>Bağlı Olduğu Region</th><th className="text-center">Bütün Regionlar (Test)</th><th className="text-right">Sil</th>
                                </tr>
                            </thead>
                            <tbody>
                                {ipRegions.filter(ip => ip.ip_address.includes(ipSearch) || ip.region_name.toLowerCase().includes(ipSearch.toLowerCase())).map((ip: any, i: number) => (
                                    <tr key={ip.id} className="border-b border-slate-700/50 hover:bg-slate-800/50">
                                        <td className="py-3 text-slate-500 font-bold">{i + 1}</td>
                                        <td className="py-3 font-mono text-blue-400 font-bold">{ip.ip_address}</td>
                                        <td className="py-2 pr-2">
                                            <select
                                                value={ip.region_id || ""}
                                                onChange={(e) => updateIpRegion(ip.id, e.target.value)}
                                                className="bg-slate-900 border border-slate-700 rounded px-2 py-1 text-xs text-emerald-400 font-bold focus:border-blue-500 outline-none max-w-[240px]"
                                            >
                                                <option value="">Təyin edilməyib...</option>
                                                {regions.map((r: any) => (
                                                    <option key={r.id} value={r.id}>{r.name}</option>
                                                ))}
                                            </select>
                                        </td>
                                        <td className="text-center">
                                            <input 
                                                type="checkbox" 
                                                checked={!!ip.allow_all_regions} 
                                                onChange={() => toggleIpAllRegions(ip.id, !!ip.allow_all_regions)}
                                                className="w-4 h-4 cursor-pointer accent-amber-500"
                                                title="Quş qoyulduqda bu İP bütün regionların işçilərini tanıyır"
                                            />
                                        </td>
                                        <td className="text-right">
                                            <button onClick={() => deleteIpRegion(ip.id)} className="bg-red-600/20 text-red-500 px-3 py-1.5 rounded text-xs hover:bg-red-600/40 font-bold">Sil</button>
                                        </td>
                                    </tr>
                                ))}
                                {ipRegions.length === 0 && (
                                    <tr><td colSpan={5} className="text-center py-4 text-slate-500">Heç bir İP qeydiyyatı yoxdur.</td></tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            {/* ZONA (REGION) İDARƏETMƏSİ */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
                <div className="flex flex-col gap-6">
                    <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                        <h3 className="text-xl font-bold text-white mb-4">Əllə Zona Yarat</h3>
                        <form onSubmit={handleCreateRegion} className="flex flex-col gap-4">
                            <input type="number" placeholder="ID (İxtiyari)" value={newRegionId} onChange={e=>setNewRegionId(e.target.value)} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                            <input type="text" required placeholder="Zonanın Adı (Məs: Xəzər)" value={newRegionName} onChange={e=>setNewRegionName(e.target.value)} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                            <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded shadow-lg">Əlavə Et</button>
                        </form>
                    </div>
                    <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                        <h3 className="text-xl font-bold text-emerald-400 mb-4">Excel-dən Yüklə (Sinxron)</h3>
                        <form onSubmit={handleUploadRegionExcel} className="flex flex-col gap-4">
                            <input type="file" accept=".xlsx" required onChange={(e: any) => setRegionExcel(e.target.files?.[0])} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm file:mr-4 file:py-1 file:px-3 file:rounded file:bg-emerald-600 file:text-white file:border-0 text-white" />
                            <button type="submit" className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-3 rounded shadow-lg">Exceli Yüklə</button>
                        </form>
                    </div>
                    <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                        <h3 className="text-xl font-bold text-blue-400 mb-4">XML-dən Yüklə (customPoints.xml)</h3>
                        <form onSubmit={handleUploadRegionXml} className="flex flex-col gap-4">
                            <input type="file" accept=".xml" required onChange={(e: any) => setRegionXml(e.target.files?.[0])} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm file:mr-4 file:py-1 file:px-3 file:rounded file:bg-blue-600 file:text-white file:border-0 text-white" />
                            <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded shadow-lg">XML-i Yüklə</button>
                        </form>
                    </div>
                </div>
                <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl h-min">
                    <div className="flex justify-between items-center mb-4 gap-3 flex-wrap">
                        <h3 className="text-xl font-bold text-white whitespace-nowrap">Mövcud Zonalar ({regions.length})</h3>
                        <div className="flex items-center gap-2 flex-1 justify-end">
                            <input type="text" placeholder="Zona axtar (İD, Ad)..." className="bg-slate-900 border border-slate-700 rounded px-3 py-1.5 focus:border-blue-500 outline-none text-sm text-white w-full max-w-xs" onChange={(e) => setRegionSearch(e.target.value)} />
                            <button onClick={deleteAllRegions} className="bg-red-600 hover:bg-red-500 text-white px-3 py-1.5 rounded text-xs font-bold whitespace-nowrap shadow-lg">Hamısını Sil</button>
                        </div>
                    </div>
                    <div className="max-h-[460px] overflow-y-auto custom-scrollbar pr-2">
                        <table className="w-full text-left text-sm">
                            <thead>
                                <tr className="border-b border-slate-700 text-slate-400 uppercase text-xs sticky top-0 bg-[#1e293b] z-10">
                                    <th className="py-3 w-16">ID</th><th className="py-3">Zona Adı</th><th className="text-right">Əməliyyat</th>
                                </tr>
                            </thead>
                            <tbody>
                                {regions.filter(r => r.name.toLowerCase().includes(regionSearch.toLowerCase()) || r.id.toString().includes(regionSearch)).map((r: any) => (
                                    <tr key={r.id} className="border-b border-slate-700/50 hover:bg-slate-800/50">
                                        <td className="py-3 font-mono text-slate-400 font-bold">{r.id}</td>
                                        <td className="py-3 text-emerald-400 font-bold">{r.name}</td>
                                        <td className="text-right flex gap-2 justify-end py-2">
                                            <button onClick={() => openRegionEditModal(r)} className="bg-yellow-600/20 text-yellow-500 px-3 py-1.5 rounded text-xs hover:bg-yellow-600/40 font-bold">Redaktə</button>
                                            <button onClick={() => deleteRegion(r.id)} className="bg-red-600/20 text-red-500 px-3 py-1.5 rounded text-xs hover:bg-red-600/40 font-bold">Sil</button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            {/* YADDAŞA NƏZARƏT VƏ E-POÇT BİLDİRİŞLƏRİ BLOKU */}
            <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl mt-6">
                <div className="flex justify-between items-center mb-4 flex-wrap gap-2">
                    <h3 className="text-xl font-bold text-white flex items-center gap-2">💾 Sistem Yaddaşına Nəzarət və E-poçt (SMTP) Tənzimləmələri</h3>
                    <span className="text-xs text-slate-400 bg-slate-900 px-3 py-1.5 rounded border border-slate-700">Son Avto-Təmizləmə: <strong className="text-emerald-400">{lastCleanupInfo}</strong></span>
                </div>

                {/* CANLI DİSK STATİSTİKASI */}
                {diskMetrics && (
                    <div className="bg-slate-900 p-4 rounded-xl border border-slate-700 mb-6">
                        <div className="flex justify-between items-center text-sm font-bold mb-2">
                            <span className="text-slate-300">Server Disk Həcmi: <strong className="text-white">{diskMetrics.used_gb} GB</strong> / {diskMetrics.total_gb} GB (Boş: <strong className="text-emerald-400">{diskMetrics.free_gb} GB</strong>)</span>
                            <span className={`px-2.5 py-0.5 rounded text-xs ${diskMetrics.percent >= 85 ? 'bg-red-900/60 text-red-300 border border-red-700' : diskMetrics.percent >= 75 ? 'bg-amber-900/60 text-amber-300 border border-amber-700' : 'bg-emerald-900/60 text-emerald-300 border border-emerald-700'}`}>
                                Doluluq: {diskMetrics.percent}%
                            </span>
                        </div>
                        <div className="w-full bg-slate-800 h-4 rounded-full overflow-hidden mb-4">
                            <div className={`h-full transition-all duration-500 ${diskMetrics.percent >= 85 ? 'bg-red-500' : diskMetrics.percent >= 75 ? 'bg-amber-500' : 'bg-emerald-500'}`} style={{ width: `${diskMetrics.percent}%` }}></div>
                        </div>
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center text-xs">
                            <div className="bg-slate-800/80 p-2.5 rounded border border-slate-700"><span className="text-slate-400 block">Ümumi Disk</span><strong className="text-white text-sm">{diskMetrics.total_gb} GB</strong></div>
                            <div className="bg-slate-800/80 p-2.5 rounded border border-slate-700"><span className="text-slate-400 block">Boş Yaddaş</span><strong className="text-emerald-400 text-sm">{diskMetrics.free_gb} GB</strong></div>
                            <div className="bg-slate-800/80 p-2.5 rounded border border-slate-700"><span className="text-slate-400 block">Keçid Şəkilləri (Loq)</span><strong className="text-amber-400 text-sm">{diskMetrics.log_images_count} ədəd ({diskMetrics.log_images_mb} MB)</strong></div>
                            <div className="bg-slate-800/80 p-2.5 rounded border border-slate-700"><span className="text-slate-400 block">İşçi Bazası Şəkilləri</span><strong className="text-blue-400 text-sm">{diskMetrics.user_images_count} ədəd ({diskMetrics.user_images_mb} MB)</strong></div>
                        </div>
                    </div>
                )}

                <form onSubmit={saveStorageAndEmailConfig} className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    {/* SOL TƏRƏF: AVTOMATİK ÖZÜNÜ QORUMA */}
                    <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-700/80 flex flex-col gap-4">
                        <label className="flex items-center gap-2 text-sm font-bold text-emerald-400 cursor-pointer">
                            <input type="checkbox" checked={autoCleanupEnabled} onChange={e => setAutoCleanupEnabled(e.target.checked)} className="w-4 h-4 accent-emerald-500" />
                            Avtomatik Yaddaş Qoruyucunu Aktivləşdir (Tövsiyə olunur)
                        </label>
                        <p className="text-xs text-slate-400 leading-relaxed">
                            Aktiv olduqda sistem hər 10 dəqiqədən bir diski yoxlayır. Yaddaş dolduqda və ya köhnə loqların vaxtı çatdıqda <strong className="text-white">işçi bazasına toxunmadan</strong> yalnız ən köhnə keçid şəkillərini avtomatik silir.
                        </p>
                        <div className="grid grid-cols-2 gap-3">
                            <div>
                                <label className="text-xs text-slate-400 block mb-1 font-bold">Kritik Silmə Həddi (%)</label>
                                <input type="number" min={50} max={98} value={maxDiskPercent} onChange={e => setMaxDiskPercent(Number(e.target.value))} className="w-full bg-slate-950 border border-slate-700 rounded p-2.5 text-sm text-white" />
                            </div>
                            <div>
                                <label className="text-xs text-slate-400 block mb-1 font-bold">Loq Saxlama Müddəti (Gün)</label>
                                <input type="number" min={1} max={3650} value={retentionDays} onChange={e => setRetentionDays(Number(e.target.value))} className="w-full bg-slate-950 border border-slate-700 rounded p-2.5 text-sm text-white" />
                            </div>
                        </div>
                        <div>
                            <label className="text-xs text-amber-400 block mb-1 font-bold">Email Xəbərdarlıq Həddi (%)</label>
                            <input type="number" min={50} max={98} value={alertThresholdPercent} onChange={e => setAlertThresholdPercent(Number(e.target.value))} className="w-full bg-slate-950 border border-amber-700/50 rounded p-2.5 text-sm text-white" />
                        </div>
                    </div>

                    {/* SAĞ TƏRƏF: E-POÇT (SMTP) TƏNZİMLƏMƏLƏRİ */}
                    <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-700/80 flex flex-col gap-3">
                        <label className="flex items-center gap-2 text-sm font-bold text-blue-400 cursor-pointer">
                            <input type="checkbox" checked={emailEnabled} onChange={e => setEmailEnabled(e.target.checked)} className="w-4 h-4 accent-blue-500" />
                            E-poçt (Email) Bildirişlərini Aktivləşdir
                        </label>
                        <div className="grid grid-cols-3 gap-3">
                            <div className="col-span-2">
                                <label className="text-xs text-slate-400 block mb-1">SMTP Server</label>
                                <input type="text" value={smtpServer} onChange={e => setSmtpServer(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded p-2 text-sm text-white" />
                            </div>
                            <div>
                                <label className="text-xs text-slate-400 block mb-1">Port</label>
                                <input type="number" value={smtpPort} onChange={e => setSmtpPort(Number(e.target.value))} className="w-full bg-slate-950 border border-slate-700 rounded p-2 text-sm text-white" />
                            </div>
                        </div>
                        <div className="grid grid-cols-2 gap-3">
                            <div>
                                <label className="text-xs text-slate-400 block mb-1">Göndərən Email (From)</label>
                                <input type="text" value={senderEmail} onChange={e => setSenderEmail(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded p-2 text-sm text-white" />
                            </div>
                            <div>
                                <label className="text-xs text-slate-400 block mb-1">SMTP Parol (Lazımdırsa)</label>
                                <input type="password" placeholder="Parolsuz relay üçün boş qoyun" value={smtpPass} onChange={e => setSmtpPass(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded p-2 text-sm text-white" />
                            </div>
                        </div>
                        <div>
                            <label className="text-xs text-emerald-400 block mb-1 font-bold">Qəbul Edən Email(lər) (Vergüllə ayırın)</label>
                            <input type="text" placeholder="admin@example.local, ops@example.local" value={receiverEmails} onChange={e => setReceiverEmails(e.target.value)} className="w-full bg-slate-950 border border-emerald-700/60 rounded p-2 text-sm text-white" />
                        </div>
                        <div className="flex gap-3 mt-2">
                            <button type="submit" className="flex-1 bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-2.5 rounded shadow-lg text-sm">
                                💾 Tənzimləmələri Yadda Saxla
                            </button>
                            <button type="button" disabled={isSendingTestMail} onClick={handleSendTestEmail} className="bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold px-4 py-2.5 rounded shadow-lg text-sm">
                                {isSendingTestMail ? "Göndərilir..." : "✉️ Test Mail Göndər"}
                            </button>
                        </div>
                    </div>
                </form>
            </div>

            <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-700 shadow-xl mt-6">
                <div className="flex justify-between items-center mb-4 gap-4 flex-wrap">
                    <h3 className="text-xl font-bold text-white whitespace-nowrap">Sistem Jurnalı (Kim, Nə vaxt, Nə edib?)</h3>
                    <div className="flex gap-3 w-full sm:w-auto">
                        <button onClick={() => setIsAuditExcelModalOpen(true)} className="bg-emerald-600 hover:bg-emerald-500 text-white px-4 py-1.5 rounded text-sm font-bold shadow-lg">Excel Yüklə</button>
                        <input type="text" placeholder="Jurnalda axtar (Admin, Əməliyyat, İP)..." className="bg-slate-900 border border-slate-700 rounded px-3 py-1.5 focus:border-blue-500 outline-none text-sm text-white w-full sm:w-80" onChange={(e) => setAuditSearch(e.target.value)} />
                    </div>
                </div>
                <div className="max-h-64 overflow-y-auto pr-2 custom-scrollbar">
                    <table className="w-full text-left text-sm">
                        <thead>
                            <tr className="border-b border-slate-700 text-slate-400 uppercase text-xs sticky top-0 bg-[#1e293b] z-10">
                                <th className="py-2">Tarix</th><th>Admin</th><th>Əməliyyat</th><th>Detallar</th><th>IP Adres</th>
                            </tr>
                        </thead>
                        <tbody>
                            {auditLogs.filter((log: any) => {
                                const searchStr = `${log.admin_name || "Sistem"} ${log.action} ${log.details} ${log.ip_address}`.toLowerCase();
                                return searchStr.includes(auditSearch.toLowerCase());
                            }).map((log: any) => (
                                <tr key={log.id} className="border-b border-slate-700/50 hover:bg-slate-800/50">
                                    <td className="py-2 text-slate-400">{log.time}</td>
                                    <td className="font-bold text-white">{log.admin_name || "Sistem"}</td>
                                    <td className="text-emerald-400 font-bold">{log.action}</td>
                                    <td className="text-slate-300">{log.details}</td>
                                    <td className="font-mono text-blue-400">{log.ip_address}</td>
                                </tr>
                            ))}
                            {auditLogs.length === 0 && <tr><td colSpan={5} className="py-4 text-center text-slate-500">Hələ ki, heç bir sistem qeydi yoxdur.</td></tr>}
                        </tbody>
                    </table>
                </div>
            </div>

        </div> 
      )}

      {activeTab === "users" && (
        <div className="bg-[#1e293b] rounded-xl p-6 border border-slate-700 shadow-xl">
          <div className="flex justify-between mb-4 gap-4">
            <div className="flex items-center gap-4">
                <h2 className="text-xl font-bold text-white whitespace-nowrap">İstifadəçilər ({filteredUsers.length})</h2>
                {currentUser.role === 'superadmin' && (
                  <button onClick={() => setIsSyncModalOpen(true)} className="bg-purple-600 hover:bg-purple-500 text-white px-3 py-1.5 rounded text-xs font-bold shadow-lg flex items-center gap-2">
                      {isSyncing ? `🔄 Sinxronlaşdırılır (${syncProgress?.percent || 0}%)` : "⚙️ Mərkəzi API Sinxronizasiya"}
                  </button>
                )}
            </div>
            <div className="flex gap-2 w-full justify-end">
                {currentUser.role === 'superadmin' && (
                    <select className="bg-slate-900 border border-slate-700 rounded px-4 py-2 text-sm text-slate-300 focus:outline-none focus:border-blue-500" onChange={(e) => { setSelectedRegionFilter(e.target.value); setUserPage(1); }}>
                        <option value="all">Bütün Regionlar</option>
                        {regions.map(r => (<option key={r.id} value={r.name}>{r.name}</option>))}
                    </select>
                )}
                <input type="text" placeholder="Axtar (Ad, Soyad, ID)..." className="bg-slate-900 border border-slate-700 rounded px-4 py-2 focus:outline-none focus:border-blue-500 w-72 text-sm text-white" onChange={(e) => { setSearch(e.target.value); setUserPage(1); }} />
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-700 text-slate-400 uppercase text-xs">
                  <th className="py-3 w-12 text-slate-500">#</th><th className="py-3">Şəkil</th><th>ID</th><th>Ad Soyad</th><th>Region</th><th>Tarix</th><th className="text-right">Əməliyyat</th>
                </tr>
              </thead>
              <tbody>
                {filteredUsers.slice((userPage - 1) * USERS_PER_PAGE, userPage * USERS_PER_PAGE).map((u: any, i: number) => (
                  <tr key={u.id} className="border-b border-slate-700/50 hover:bg-slate-800/50">
                    <td className="py-2 text-slate-500 font-bold">{(userPage - 1) * USERS_PER_PAGE + i + 1}</td>
                    <td className="py-2">
                        {u.image_url ? (
                            <img 
                                onClick={() => setEnlargedImg(`${API_URL}${u.image_url}`)} 
                                src={`${API_URL}${u.image_url}`} 
                                onError={(e: any) => {
                                    const img = e.currentTarget;
                                    const retries = Number(img.dataset.retries || 0);
                                    if (retries < 3) {
                                        img.dataset.retries = String(retries + 1);
                                        setTimeout(() => {
                                            img.src = `${API_URL}${u.image_url}?r=${retries + 1}`;
                                        }, 600 * (retries + 1));
                                    }
                                }}
                                className="w-12 h-12 object-cover rounded-md border border-slate-600 cursor-pointer hover:border-blue-400 transition-all" 
                            />
                        ) : <span className="text-rose-400 text-xs font-bold">Şəkilsiz</span>}
                    </td>
                    <td className="font-mono text-blue-400 font-bold">{u.qr_id || "---"}</td>
                    <td className="font-bold text-white">{u.first_name} {u.last_name}</td>
                    <td className="text-emerald-400">{u.region_name || "Mərkəzi"}</td>
                    <td className="text-slate-400">{u.date}</td>
                    <td className="text-right gap-2 flex justify-end items-center py-4">
                      <button onClick={() => openEditModal(u)} className="bg-yellow-600/20 text-yellow-500 px-3 py-1.5 rounded text-xs hover:bg-yellow-600/40 font-bold mr-2">Redaktə</button>
                      {(currentUser.role === 'superadmin' || (currentUser.role === 'manual' && currentUser?.permissions?.delete_data)) && (
                          <button onClick={() => deleteUser(u.id)} className="bg-red-600/20 text-red-500 px-3 py-1.5 rounded text-xs hover:bg-red-600/40 font-bold">Sil</button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {filteredUsers.length > USERS_PER_PAGE && (
            <div className="flex justify-between items-center mt-4 pt-4 border-t border-slate-700 text-sm">
              <span className="text-slate-400">
                Göstərilir: <strong className="text-white">{(userPage - 1) * USERS_PER_PAGE + 1} - {Math.min(userPage * USERS_PER_PAGE, filteredUsers.length)}</strong> (Cəmi: {filteredUsers.length})
              </span>
              <div className="flex gap-2 items-center">
                <button disabled={userPage === 1} onClick={() => setUserPage(p => Math.max(1, p - 1))} className="bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-white px-4 py-1.5 rounded font-bold border border-slate-600">⬅️ Əvvəlki</button>
                <span className="px-3 py-1.5 bg-slate-900 rounded border border-slate-700 text-blue-400 font-bold">Səhifə {userPage} / {Math.ceil(filteredUsers.length / USERS_PER_PAGE)}</span>
                <button disabled={userPage >= Math.ceil(filteredUsers.length / USERS_PER_PAGE)} onClick={() => setUserPage(p => p + 1)} className="bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-white px-4 py-1.5 rounded font-bold border border-slate-600">Növbəti ➡️</button>
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === "logs" && (
        <div className="bg-[#1e293b] rounded-xl p-6 border border-slate-700 shadow-xl">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-bold text-white">Son Keçidlər (Canlı)</h2>
            <div className="flex gap-3">
                {(currentUser.role === 'superadmin' || (currentUser.role === 'manual' && currentUser?.permissions?.export_excel)) && (
                    <button onClick={() => setIsExcelModalOpen(true)} className="bg-emerald-600 hover:bg-emerald-500 text-white px-4 py-2 rounded text-sm font-bold shadow-lg">Excel Yüklə (XLSX)</button>
                )}
                
                {currentUser.role === 'superadmin' && (
                    <button onClick={() => setIsCleanupModalOpen(true)} className="bg-red-900/50 hover:bg-red-800 border border-red-700 text-red-200 px-4 py-2 rounded text-sm font-bold shadow-lg">Təmizlə</button>
                )}
                
                <input type="text" placeholder="Axtar (İşçi İD, Yük Barkodu, Status)..." className="bg-slate-900 border border-slate-700 rounded px-4 py-2 focus:outline-none focus:border-blue-500 w-80 text-sm text-white" onChange={(e) => setLogSearch(e.target.value)} />
            </div>
          </div>
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-700 text-slate-400 uppercase text-xs">
                <th className="py-3 w-12 text-slate-500">#</th><th className="py-3">Keçid Şəkli</th><th>Tarix & Saat</th><th>İşçi ID</th><th>Şəxs</th><th>Yük Barkodu</th><th>Region</th><th>Status</th>
              </tr>
            </thead>
            <tbody>
              {filteredLogs.map((l: any, i: number) => (
                <tr key={l.id} className="border-b border-slate-700/50 hover:bg-slate-800/50">
                  <td className="py-2 text-slate-500 font-bold">{i + 1}</td>
                  <td className="py-2">
                      {l.image_url ? (
                          <img onClick={() => setEnlargedImg(`${API_URL}${l.image_url}`)} src={`${API_URL}${l.image_url}`} className="w-16 h-12 object-cover rounded border border-slate-600 cursor-pointer hover:border-emerald-400 transition-all" />
                      ) : <span className="text-slate-600 text-xs">Şəkil yoxdur</span>}
                  </td>
                  <td className="text-slate-400">{l.time}</td>
                  <td className="font-mono text-blue-400 font-bold">{l.qr_id || "---"}</td>
                  <td className="font-bold text-white">{(l.first_name || l.last_name) ? `${l.first_name || ""} ${l.last_name || ""}` : "Adsız"}</td>
                  <td className="font-mono text-yellow-400 font-bold bg-slate-900/50 px-2 py-1 rounded">{l.cargo_barcode || "---"}</td>
                  <td className="text-purple-400">{l.region_name || "Mərkəzi"}</td>
                  <td><span className={`px-3 py-1 rounded-full text-xs border font-bold ${l.status.includes('Qadağan') ? 'bg-red-900/50 text-red-400 border-red-800' : 'bg-emerald-900/50 text-emerald-400 border-emerald-800'}`}>{l.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {isModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center backdrop-blur-sm z-50">
          <div className="bg-[#1e293b] p-8 rounded-xl border border-slate-600 w-[450px] shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-black text-white">{isEditMode ? "İstifadəçini Redaktə Et" : "Yeni İstifadəçi Əlavə Et"}</h2>
              <button onClick={closeModal} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>
            <form onSubmit={handleRegisterOrEdit} className="flex flex-col gap-4">
              <div className="grid grid-cols-2 gap-3">
                <input type="text" placeholder="Ad" value={firstName} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" onChange={e => setFirstName(e.target.value)} />
                <input type="text" placeholder="Soyad" value={lastName} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" onChange={e => setLastName(e.target.value)} />
              </div>
              <input type="text" placeholder="Ata Adı" value={fatherName} className="bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" onChange={e => setFatherName(e.target.value)} />
              
              <div className="p-4 bg-slate-900/50 rounded-lg border border-emerald-900/50 flex flex-col gap-3">
                 <label className="text-xs text-emerald-500 font-bold uppercase tracking-wider">Regional Məlumatlar</label>
                 <select required={!isEditMode} value={currentUser.role === 'superadmin' ? regionName : (currentUser.region_name || "")} 
                       disabled={currentUser.role !== 'superadmin'}
                       className="bg-slate-900 border border-emerald-700/50 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white disabled:opacity-50 w-full" 
                       onChange={e => setRegionName(e.target.value)}>
                    <option value="">Bölgə seçin...</option>
                    {regions.map(r => <option key={r.id} value={r.name}>{r.name}</option>)}
                 </select>
                 <input type="text" placeholder="İşçi ID" value={qrId} className="bg-slate-900 border border-emerald-700/50 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" onChange={e => setQrId(e.target.value.replace(/[^a-zA-Z0-9]/g, ''))} />
              </div>
              
              <input type="file" required={!isEditMode} accept="image/*" className="bg-slate-900 border border-slate-700 rounded p-3 text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:bg-blue-600 file:text-white" onChange={(e: any) => setFile(e.target.files?.[0])} />
              <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded mt-2 shadow-lg">{isEditMode ? "Yadda Saxla" : "Sistemə Daxil Et"}</button>
            </form>
          </div>
        </div>
      )}

      {isPassModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className="bg-[#1e293b] p-8 rounded-xl border border-slate-600 w-[400px] shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-black text-white">Parolu Dəyiş</h2>
              <button onClick={() => {setIsPassModalOpen(false); setPassError(""); setOldPass(""); setNewPass(""); setConfirmNewPass(""); setShowPass(false);}} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>
            <form onSubmit={handleChangePassword} className="flex flex-col gap-4">
              
              <div className="relative">
                <input type={showPass ? "text" : "password"} required placeholder="Cari (Köhnə) Parol" value={oldPass} onChange={e=>setOldPass(e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white pr-10" />
              </div>
              
              <div className="relative">
                <input type={showPass ? "text" : "password"} required placeholder="Yeni Parol" value={newPass} onChange={e=>setNewPass(e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white pr-10" />
                <button type="button" onClick={() => setShowPass(!showPass)} className="absolute right-3 top-3 text-slate-400 hover:text-white" title="Göstər / Gizlət">
                  {showPass ? "🙈" : "👁️"}
                </button>
              </div>

              <div className="relative">
                <input type={showPass ? "text" : "password"} required placeholder="Yeni Parolun Təkrarı" value={confirmNewPass} onChange={e=>setConfirmNewPass(e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white pr-10" />
              </div>

              {passError && <p className="text-red-500 text-sm font-bold text-center">{passError}</p>}
              <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded mt-2 shadow-lg">Yadda Saxla</button>
            </form>
          </div>
        </div>
      )}

      {isCleanupModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-[60] backdrop-blur-sm">
          <div className="bg-[#1e293b] p-8 rounded-xl border border-red-900/50 w-[400px] shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-black text-red-400">Yaddaşı Təmizlə</h2>
              <button onClick={() => setIsCleanupModalOpen(false)} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>
            <p className="text-sm text-slate-400 mb-5">Tarix aralığını seçin. Bu aralıqdakı məlumat bazası qeydləri və <strong className="text-white">bütün fiziki şəkillər (.JPG)</strong> serverdən birdəfəlik silinəcək.</p>
            <div className="flex flex-col gap-5">
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Başlanğıc Tarixi</label>
                  <input type="date" value={cleanupStartDate} onChange={e=>setCleanupStartDate(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-red-500 outline-none text-white" />
              </div>
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Bitiş Tarixi</label>
                  <input type="date" value={cleanupEndDate} onChange={e=>setCleanupEndDate(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-red-500 outline-none text-white" />
              </div>
              <button onClick={executeCleanup} className="bg-red-600 hover:bg-red-500 text-white font-bold py-3 rounded mt-2 shadow-lg flex justify-center items-center gap-2">
                 Birdəfəlik Sil
              </button>
            </div>
          </div>
        </div>
      )}

      {isExcelModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className="bg-[#1e293b] p-8 rounded-xl border border-slate-600 w-[400px] shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-black text-white">XLSX Export (Filtr)</h2>
              <button onClick={() => setIsExcelModalOpen(false)} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>
            <div className="flex flex-col gap-5">
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Başlanğıc Tarixi</label>
                  <input type="date" value={excelStartDate} onChange={e=>setExcelStartDate(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" />
              </div>
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Bitiş Tarixi</label>
                  <input type="date" value={excelEndDate} onChange={e=>setExcelEndDate(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" />
              </div>
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Axtarış (İD, Ad, Barkod)</label>
                  <input type="text" placeholder="İxtiyari..." value={excelSearch} onChange={e=>setExcelSearch(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" />
              </div>
              <button onClick={downloadExcel} className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-3 rounded mt-2 shadow-lg flex justify-center items-center gap-2">
                 Hesabatı Yüklə (.xlsx)
              </button>
            </div>
          </div>
        </div>
      )}

      {isRegionModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center backdrop-blur-sm z-50">
            <div className="bg-[#1e293b] p-8 rounded-xl border border-slate-600 w-[400px] shadow-2xl">
                <div className="flex justify-between items-center mb-6">
                    <h2 className="text-2xl font-black text-white">Zonanı Redaktə Et</h2>
                    <button onClick={() => setIsRegionModalOpen(false)} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
                </div>
                <form onSubmit={handleEditRegion} className="flex flex-col gap-4">
                    <div>
                        <label className="text-xs text-slate-400 font-bold uppercase">ID Nömrəsi</label>
                        <input type="number" required value={editRegionNewId} onChange={e=>setEditRegionNewId(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                    </div>
                    <div>
                        <label className="text-xs text-slate-400 font-bold uppercase">Zona Adı</label>
                        <input type="text" required value={editRegionName} onChange={e=>setEditRegionName(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-blue-500 outline-none text-white" />
                    </div>
                    <button type="submit" className="bg-yellow-600 hover:bg-yellow-500 text-white font-bold py-3 rounded mt-2 shadow-lg">Yadda Saxla</button>
                </form>
            </div>
        </div>
      )}

      {isAuditExcelModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className="bg-[#1e293b] p-8 rounded-xl border border-slate-600 w-[400px] shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-black text-white">Audit Jurnalı Export</h2>
              <button onClick={() => setIsAuditExcelModalOpen(false)} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>
            <div className="flex flex-col gap-5">
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Başlanğıc Tarixi</label>
                  <input type="date" value={auditExcelStartDate} onChange={e=>setAuditExcelStartDate(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" />
              </div>
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Bitiş Tarixi</label>
                  <input type="date" value={auditExcelEndDate} onChange={e=>setAuditExcelEndDate(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" />
              </div>
              <div>
                  <label className="text-xs text-slate-400 font-bold uppercase">Axtarış Filtri</label>
                  <input type="text" placeholder="İxtiyari..." value={auditExcelSearch} onChange={e=>setAuditExcelSearch(e.target.value)} className="w-full mt-1 bg-slate-900 border border-slate-700 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white" />
              </div>
              <button onClick={downloadAuditExcel} className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-3 rounded mt-2 shadow-lg flex justify-center items-center gap-2">
                 Hesabatı Yüklə (.xlsx)
              </button>
            </div>
          </div>
        </div>
      )}

      {enlargedImg && (
        <div className="fixed inset-0 bg-black/90 flex items-center justify-center z-[100] backdrop-blur-sm" onClick={() => setEnlargedImg(null)}>
            <div className="relative">
                <button onClick={() => setEnlargedImg(null)} className="absolute -top-10 right-0 text-white hover:text-red-500 font-bold text-3xl">✕</button>
                <img src={enlargedImg} className="max-w-[80vw] max-h-[80vh] rounded-lg shadow-2xl border-2 border-slate-600" onClick={(e) => e.stopPropagation()} />
            </div>
        </div>
      )}

      {isAdminEditModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center backdrop-blur-sm z-50">
          <div className="bg-[#1e293b] p-8 rounded-xl border border-slate-600 w-[450px] shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-black text-white">Admini Redaktə Et</h2>
              <button onClick={() => setIsAdminEditModalOpen(false)} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>
            <form onSubmit={handleEditAdmin} className="flex flex-col gap-4">
                <select className="bg-slate-900 border border-slate-700 rounded p-3 text-sm text-slate-300 focus:border-blue-500 outline-none" value={newAdminRole} onChange={e=>setNewAdminRole(e.target.value)}>
                    <option value="subadmin">Region Admini (Məhdud)</option>
                    <option value="superadmin">SuperAdmin (Tam İcazə)</option>
                    <option value="manual">Manual (Xüsusi İcazələr)</option>
                </select>

                {newAdminRole === 'manual' && (
                    <div className="flex flex-col gap-2 p-3 bg-slate-800 rounded border border-slate-600 mt-2">
                        <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={permAllRegions} onChange={e => setPermAllRegions(e.target.checked)} /> Bütün Regionları Görə Bilsin</label>
                        <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={permManageUsers} onChange={e => setPermManageUsers(e.target.checked)} /> İstifadəçi Yarat / Redaktə Et</label>
                        <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={permExportExcel} onChange={e => setPermExportExcel(e.target.checked)} /> Excel Yükləyə Bilsin</label>
                        <label className="flex items-center gap-2 text-sm text-rose-400 font-bold"><input type="checkbox" checked={permDeleteData} onChange={e => setPermDeleteData(e.target.checked)} /> Məlumat Silə Bilsin (Təhlükəli)</label>
                    </div>
                )}

                {(newAdminRole === 'subadmin' || (newAdminRole === 'manual' && !permAllRegions)) && (
                    <select required value={newAdminRegion} onChange={e=>setNewAdminRegion(e.target.value)} className="bg-slate-900 border border-emerald-700/50 rounded p-3 text-sm focus:border-emerald-500 outline-none text-white w-full">
                        <option value="">İdarə edəcəyi Regionu seçin...</option>
                        {regions.map(r => <option key={r.id} value={r.name}>{r.name}</option>)}
                    </select>
                )}
                <button type="submit" className="bg-yellow-600 hover:bg-yellow-500 text-white font-bold py-3 rounded mt-2 shadow-lg">Yadda Saxla</button>
            </form>
          </div>
        </div>
      )}

      {isSyncModalOpen && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center backdrop-blur-sm z-50">
          <div className="bg-[#1e293b] p-6 rounded-xl border border-slate-600 w-[600px] shadow-2xl flex flex-col gap-4">
            <div className="flex justify-between items-center border-b border-slate-700 pb-3">
              <h2 className="text-xl font-black text-white">Mərkəzi API Sinxronizasiya Mərkəzi</h2>
              <button onClick={() => setIsSyncModalOpen(false)} className="text-slate-400 hover:text-red-400 font-bold text-xl">✕</button>
            </div>

            {/* CANLI FAİZ VƏ STATUS */}
            <div className="bg-slate-900 p-4 rounded-lg border border-slate-700">
              <div className="flex justify-between text-sm font-bold mb-2">
                <span className="text-purple-400">Status: {syncProgress?.is_running ? `İşləyir -> ${syncProgress?.current_region}` : "Dayanıb / Hazırdır"}</span>
                <span className="text-emerald-400">{syncProgress?.percent || 0}% ({syncProgress?.completed_regions || 0}/{syncProgress?.total_regions || 0} Region)</span>
              </div>
              <div className="w-full bg-slate-800 h-4 rounded-full overflow-hidden mb-3">
                <div className="bg-emerald-500 h-full transition-all duration-500" style={{ width: `${syncProgress?.percent || 0}%` }}></div>
              </div>
              <div className="grid grid-cols-4 gap-2 text-center text-xs">
                <div className="bg-slate-800 p-2 rounded"><span className="text-slate-400 block">Yeni İşçi</span><strong className="text-emerald-400 text-sm">+{syncProgress?.added || 0}</strong></div>
                <div className="bg-slate-800 p-2 rounded"><span className="text-slate-400 block">Şəkil Bərpa</span><strong className="text-blue-400 text-sm">+{syncProgress?.updated_images || 0}</strong></div>
                <div className="bg-slate-800 p-2 rounded"><span className="text-slate-400 block">Şəkilsiz</span><strong className="text-yellow-400 text-sm">{syncProgress?.no_image_count || 0}</strong></div>
                <div className="bg-slate-800 p-2 rounded"><span className="text-slate-400 block">Tam Hazır</span><strong className="text-slate-300 text-sm">{syncProgress?.skipped || 0}</strong></div>
              </div>
            </div>

            {/* QUŞLARLA CANLI JURNAL */}
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 h-48 overflow-y-auto font-mono text-xs flex flex-col gap-1 custom-scrollbar">
              {syncProgress?.logs?.length > 0 ? syncProgress.logs.map((log: string, idx: number) => (
                <div key={idx} className="text-slate-300">{log}</div>
              )) : <div className="text-slate-500 text-center mt-16">Hələ ki əməliyyat loqu yoxdur...</div>}
            </div>

            {/* İDARƏETMƏ DÜYMƏLƏRİ */}
            <div className="flex gap-3">
              <button disabled={isSyncing} onClick={() => startSyncProcess(false)} className="flex-1 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold py-2.5 rounded shadow-lg text-sm">
                ▶️ Qaldığı Yerdən Davam Et (və ya Başla)
              </button>
              <button disabled={isSyncing} onClick={() => startSyncProcess(true)} className="bg-amber-600 hover:bg-amber-500 disabled:opacity-50 text-white font-bold px-4 py-2.5 rounded shadow-lg text-sm">
                🔄 Sıfırdan Yoxla
              </button>
            </div>

            {/* AVTOMATİK SAAT VƏ GÜN TƏNZİMLƏMƏSİ */}
            <div className="bg-slate-900/70 p-4 rounded-lg border border-indigo-900/50 mt-1">
              <div className="flex items-center justify-between mb-3">
                <label className="flex items-center gap-2 text-sm font-bold text-indigo-300 cursor-pointer">
                  <input type="checkbox" checked={autoSyncEnabled} onChange={e => setAutoSyncEnabled(e.target.checked)} className="w-4 h-4" />
                  Avtomatik Sinxronizasiyanı Aktivləşdir
                </label>
                <span className="text-xs text-slate-500">Son: {syncProgress?.last_run || "Yoxdur"}</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="flex-1">
                  <label className="text-xs text-slate-400 block mb-1">Saat (Məs: 04:00)</label>
                  <input type="time" value={autoSyncTime} onChange={e => setAutoSyncTime(e.target.value)} className="w-full bg-slate-800 border border-slate-700 rounded p-2 text-sm text-white" />
                </div>
                <div className="flex-1">
                  <label className="text-xs text-slate-400 block mb-1">Neçə gündən bir?</label>
                  <input type="number" min={1} max={30} value={autoSyncDays} onChange={e => setAutoSyncDays(Number(e.target.value))} className="w-full bg-slate-800 border border-slate-700 rounded p-2 text-sm text-white" />
                </div>
                <button onClick={saveAutoSyncConfig} className="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-4 py-2 rounded text-sm mt-5 shadow-lg">
                  Cədvəli Saxla
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="fixed bottom-1 right-1 opacity-10 text-[6px] text-slate-500 pointer-events-none select-none">Created by EA103</div>
    </div>
  );
}

