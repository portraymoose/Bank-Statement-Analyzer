export const uploadBankStatement = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  try {
    // Updated to 127.0.0.1 to match the curl command provided
    const response = await fetch("http://localhost:8000/api/upload", {
      method: "POST",
      body: formData,
      headers: {
        Accept: "application/json",
      },
    });

    if (!response.ok) {
      throw new Error(`Upload failed with status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("API Error:", error);
    throw error;
  }
};
