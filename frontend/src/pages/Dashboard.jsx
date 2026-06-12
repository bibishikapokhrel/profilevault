import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api";
import { removeToken, getToken } from "../auth";

export default function Dashboard() {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const [profilePhoto, setProfilePhoto] = useState(null);
  const [privateDocument, setPrivateDocument] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState(false);
  const [editingName, setEditingName] = useState(false);
  const [newDisplayName, setNewDisplayName] = useState("");

  useEffect(() => {
    async function loadData() {
      try {
        const [userData, docsData] = await Promise.all([
          apiRequest("/users/me"),
          apiRequest("/upload/documents"),
        ]);
        setUser(userData);
        setDocuments(docsData);
      } catch {
        removeToken();
        navigate("/signin");
      }
    }
    loadData();
  }, [navigate]);

  function handleLogout() {
    removeToken();
    navigate("/signin");
  }

  async function handleProfilePhotoUpload() {
    setError("");
    if (!profilePhoto) return setError("Choose a photo first.");
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", profilePhoto);

      const response = await fetch(
        `${import.meta.env.VITE_API_URL}/upload/photo`,
        {
          method: "POST",
          headers: { Authorization: `Bearer ${getToken()}` },
          body: formData,
        }
      );
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Upload failed");

      setUser((prev) => ({ ...prev, profile_photo_url: result.photo_url }));
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function handlePrivateDocumentUpload() {
    setError("");
    if (!privateDocument) return setError("Choose a document first.");
    setUploading(true);
    try {
      const { upload_url, s3_key } = await apiRequest("/upload/document/url", {
        method: "POST",
        body: JSON.stringify({ filename: privateDocument.name }),
      });

      await fetch(upload_url, {
        method: "PUT",
        body: privateDocument,
      });

      const result = await apiRequest("/upload/document/confirm", {
        method: "POST",
        body: JSON.stringify({ s3_key, filename: privateDocument.name }),
      });

      setDocuments((prev) => [
        ...prev,
        { id: result.document_id, filename: privateDocument.name },
      ]);
      setPrivateDocument(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleDownload(doc) {
    try {
      const { download_url } = await apiRequest(
        `/upload/document/${doc.id}/url`
      );
      window.open(download_url, "_blank");
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDeleteDocument(doc) {
    if (!window.confirm(`Delete "${doc.filename}"?`)) return;
    try {
      await apiRequest(`/upload/document/${doc.id}`, { method: "DELETE" });
      setDocuments((prev) => prev.filter((d) => d.id !== doc.id));
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleUpdateProfile() {
    if (!newDisplayName.trim()) return setError("Display name cannot be empty.");
    try {
      const updated = await apiRequest("/users/me", {
        method: "PATCH",
        body: JSON.stringify({ display_name: newDisplayName.trim() }),
      });
      setUser((prev) => ({ ...prev, display_name: updated.display_name }));
      setEditingName(false);
      setNewDisplayName("");
    } catch (err) {
      setError(err.message);
    }
  }

  if (!user) return <div className="page">Loading...</div>;

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <div>
          <h1>Dashboard</h1>
          <p>Welcome, {user.display_name || user.email}</p>
        </div>
        <button onClick={handleLogout}>Logout</button>
      </header>

      {error && <p className="error">{error}</p>}

      <section className="grid">
        <div className="panel">
          <h2>Profile</h2>
          <p><strong>Email:</strong> {user.email}</p>
          <p>
            <strong>Name:</strong>{" "}
            {editingName ? (
              <>
                <input
                  value={newDisplayName}
                  onChange={(e) => setNewDisplayName(e.target.value)}
                  placeholder={user.display_name}
                />
                <button onClick={handleUpdateProfile}>Save</button>
                <button onClick={() => setEditingName(false)}>Cancel</button>
              </>
            ) : (
              <>
                {user.display_name}{" "}
                <button onClick={() => { setNewDisplayName(user.display_name); setEditingName(true); }}>
                  Edit
                </button>
              </>
            )}
          </p>
          {user.profile_photo_url ? (
            <img
              className="profile-photo"
              src={user.profile_photo_url}
              alt="Profile"
            />
          ) : (
            <div className="photo-placeholder">No profile photo</div>
          )}
        </div>

        <div className="panel">
          <h2>Profile photo</h2>
          <p>Uploaded directly — stored as public in Floci.</p>
          <input
            type="file"
            accept="image/*"
            onChange={(e) => setProfilePhoto(e.target.files[0])}
          />
          <button onClick={handleProfilePhotoUpload} disabled={uploading}>
            {uploading ? "Uploading..." : "Upload photo"}
          </button>
          {profilePhoto && <p>Selected: {profilePhoto.name}</p>}
        </div>

        <div className="panel">
          <h2>Upload document</h2>
          <p>Uses presigned URL — stored as private in Floci.</p>
          <input
            type="file"
            accept=".pdf,image/*"
            onChange={(e) => setPrivateDocument(e.target.files[0])}
          />
          <button onClick={handlePrivateDocumentUpload} disabled={uploading}>
            {uploading ? "Uploading..." : "Upload document"}
          </button>
          {privateDocument && <p>Selected: {privateDocument.name}</p>}
        </div>

        <div className="panel">
          <h2>My documents</h2>
          <p>Download links expire in 15 minutes.</p>
          {documents.length === 0 ? (
            <p>No documents yet.</p>
          ) : (
            <ul>
              {documents.map((doc) => (
                <li key={doc.id}>
                  {doc.filename}{" "}
                  <button onClick={() => handleDownload(doc)}>
                    Get download link
                  </button>{" "}
                  <button onClick={() => handleDeleteDocument(doc)}>
                    Delete
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </div>
  );
}
