import { useState } from "react";
import "./App.css";

function App() {
  const [activeTab, setActiveTab] = useState("encrypt");

  const [matrixSize, setMatrixSize] = useState(2);
  const [matrix, setMatrix] = useState(
    Array.from({ length: 2 }, () => Array(2).fill(""))
  );

  const [plaintext, setPlaintext] = useState("");
  const [hillResult, setHillResult] = useState("");
  const [sdesResult, setSdesResult] = useState("");
  const [sdesKey, setSdesKey] = useState("");
  const [image, setImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  
  const [stegoImage, setStegoImage] = useState(null);

  const [decryptImage, setDecryptImage] = useState(null);
  const [decryptImagePreview, setDecryptImagePreview] = useState(null);
  const [decryptSdesKey, setDecryptSdesKey] = useState("");
  const [decryptMatrixSize, setDecryptMatrixSize] = useState(2);
  const [decryptMatrix, setDecryptMatrix] = useState(
     [
    [3, 3],
    [2, 5]
     ]
  );
  const [decryptedText, setDecryptedText] = useState("");

  // -----------------------------
  // Hill Matrix
  // -----------------------------

  const changeMatrixSize = (size) => {
    setMatrixSize(size);
    setMatrix(
      Array.from({ length: size }, () => Array(size).fill(""))
    );
  };

  const updateMatrix = (row, col, value) => {
    const newMatrix = matrix.map((r) => [...r]);
    newMatrix[row][col] = value;
    setMatrix(newMatrix);
  };

  const changeDecryptMatrixSize = (size) => {
    setDecryptMatrixSize(size);
    setDecryptMatrix(
      Array.from({ length: size }, () => Array(size).fill(""))
    );
  };

  const updateDecryptMatrix = (row, col, value) => {
    const newMatrix = decryptMatrix.map((r) => [...r]);
    newMatrix[row][col] = value;
    setDecryptMatrix(newMatrix);
  };

  // -----------------------------
  // Image Upload
  // -----------------------------

  const handleImageUpload = (event) => {
    const file = event.target.files[0];

    if (!file) return;

    setImage(file);
    setImagePreview(URL.createObjectURL(file));
  };

  const handleDecryptImageUpload = (event) => {
    const file = event.target.files[0];

    if (!file) return;

    setDecryptImage(file);
    setDecryptImagePreview(URL.createObjectURL(file));
  };

  // -----------------------------
  // Temporary Encryption
  // -----------------------------

  const handleEncrypt = async () => {

  if (!plaintext.trim()) {
    alert("Please enter plain text.");
    return;
  }

  if (
    !sdesKey ||
    sdesKey.length !== 10 ||
    !/^[01]+$/.test(sdesKey)
  ) {
    alert(
      "S-DES key must contain exactly 10 binary digits."
    );
    return;
  }

  if (!image) {
    alert("Please select an image.");
    return;
  }

  try {

    const formData = new FormData();

    formData.append(
      "plaintext",
      plaintext
    );

    formData.append(
      "matrix",
      JSON.stringify(matrix)
    );

    formData.append(
      "sdes_key",
      sdesKey
    );

    formData.append(
      "image",
      image
    );


    const response = await fetch(
      "https://hybridsteg.onrender.com/encrypt",
      {
        method: "POST",
        body: formData
      }
    );


    const data = await response.json();


    if (!response.ok) {

      throw new Error(
        data.detail || "Encryption failed."
      );

    }


    setHillResult(
      data.hill_result
    );

    setSdesResult(
      data.sdes_result
    );


    // Create downloadable stego image

    const imageUrl =
      `data:image/png;base64,${data.image}`;

    setImagePreview(
      imageUrl
    );


    // Store the generated image
    // so the download button can use it

    setStegoImage(
      imageUrl
    );


  } catch (error) {

    alert(
      error.message
    );

  }

};


  // -----------------------------
  // Temporary Decryption
  // -----------------------------

  // -----------------------------
// Backend Decryption
// -----------------------------

const handleDecrypt = async () => {

  if (!decryptImage) {
    alert("Please upload the stego image.");
    return;
  }

  if (
    !decryptSdesKey ||
    decryptSdesKey.length !== 10 ||
    !/^[01]+$/.test(decryptSdesKey)
  ) {
    alert(
      "S-DES key must contain exactly 10 binary digits."
    );
    return;
  }

  // Check that matrix values are filled
  const validMatrix = decryptMatrix.every(
    (row) =>
      row.every(
        (value) => value !== "" && value !== null
      )
  );

  if (!validMatrix) {
    alert("Please fill all Hill Cipher matrix values.");
    return;
  }

  try {

    const formData = new FormData();

    // Stego image
    formData.append(
      "image",
      decryptImage
    );

    // S-DES key
    formData.append(
      "sdes_key",
      decryptSdesKey
    );

    // Hill matrix
    formData.append(
      "matrix",
      JSON.stringify(decryptMatrix)
    );

    const response = await fetch(
      "https://hybridsteg.onrender.com/decrypt",
      {
        method: "POST",
        body: formData
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Decryption failed."
      );
    }

    setDecryptedText(
      data.plaintext
    );

  } catch (error) {

    console.error(
      "Decryption error:",
      error
    );

    alert(
      error.message
    );
  }
};

  return (
    <div className="app">

      {/* Header */}

      <header className="header">
        <div className="logo">
          <div className="logo-icon">S</div>

          <div>
            <h1>HybridSteg</h1>
            <p>Multi-Layer Encryption & Steganography</p>
          </div>
        </div>

        <div className="security-badge">
          🔒 Secure Processing
        </div>
      </header>


      {/* Main Container */}

      <main className="container">

        {/* Tabs */}

        <div className="tabs">

          <button
            className={`tab ${
              activeTab === "encrypt" ? "active" : ""
            }`}
            onClick={() => setActiveTab("encrypt")}
          >
            🔐 Encrypt
          </button>

          <button
            className={`tab ${
              activeTab === "decrypt" ? "active" : ""
            }`}
            onClick={() => setActiveTab("decrypt")}
          >
            🔓 Decrypt
          </button>

        </div>


        {/* ========================= */}
        {/* ENCRYPT TAB */}
        {/* ========================= */}

        {activeTab === "encrypt" && (

          <div className="workflow">

            <div className="intro">
              <h2>Encrypt Your Secret Message</h2>

              <p>
                Protect your message using a three-layer security
                process: Hill Cipher → S-DES → Steganography.
              </p>
            </div>


            {/* Step 1 */}

            <section className="card">

              <div className="step-number">01</div>

              <div className="card-content">

                <h3>Enter Plain Text</h3>

                <p className="description">
                  Enter the message you want to encrypt and hide.
                </p>

                <textarea
                  className="textarea"
                  placeholder="Type your secret message here..."
                  value={plaintext}
                  onChange={(e) =>
                    setPlaintext(e.target.value)
                  }
                />

                <div className="character-count">
                  {plaintext.length} characters
                </div>

              </div>

            </section>


            {/* Step 2 */}

            <section className="card">

              <div className="step-number">02</div>

              <div className="card-content">

                <h3>Hill Cipher</h3>

                <p className="description">
                  Select the matrix size and enter the encryption
                  matrix.
                </p>


                <div className="matrix-selection">

                  <label>Matrix Size</label>

                  <div className="radio-group">

                    <label className="radio-option">

                      <input
                        type="radio"
                        checked={matrixSize === 2}
                        onChange={() => changeMatrixSize(2)}
                      />

                      <span>2 × 2</span>

                    </label>


                    <label className="radio-option">

                      <input
                        type="radio"
                        checked={matrixSize === 3}
                        onChange={() => changeMatrixSize(3)}
                      />

                      <span>3 × 3</span>

                    </label>

                  </div>

                </div>


                <label className="input-label">
                  Encryption Matrix
                </label>

                <div className="matrix">

                  {matrix.map((row, rowIndex) => (

                    <div
                      className="matrix-row"
                      key={rowIndex}
                    >

                      {row.map((value, colIndex) => (

                        <input
                          key={colIndex}
                          type="number"
                          className="matrix-input"
                          value={value}
                          onChange={(e) =>
                            updateMatrix(
                              rowIndex,
                              colIndex,
                              e.target.value
                            )
                          }
                        />

                      ))}

                    </div>

                  ))}

                </div>


                {hillResult && (

                  <div className="result-box">

                    <div className="result-title">
                      Hill Cipher Output
                    </div>

                    <div className="result-content">
                      {hillResult}
                    </div>

                  </div>

                )}

              </div>

            </section>


            {/* Step 3 */}

            <section className="card">

              <div className="step-number">03</div>

              <div className="card-content">

                <h3>S-DES Encryption</h3>

                <p className="description">
                  Enter a 10-bit secret key for Simplified DES.
                </p>

                <label className="input-label">
                  S-DES Secret Key
                </label>

                <input
                  type="text"
                  className="text-input binary-input"
                  maxLength="10"
                  placeholder="Example: 1010000010"
                  value={sdesKey}
                  onChange={(e) =>
                    setSdesKey(
                      e.target.value.replace(/[^01]/g, "")
                    )
                  }
                />

                <div className="key-hint">
                  Enter exactly 10 binary digits (0 or 1).
                </div>


                {sdesResult && (

                  <div className="result-box">

                    <div className="result-title">
                      S-DES Output
                    </div>

                    <div className="result-content mono">
                      {sdesResult}
                    </div>

                  </div>

                )}

              </div>

            </section>


            {/* Step 4 */}

            <section className="card">

              <div className="step-number">04</div>

              <div className="card-content">

                <h3>Steganography</h3>

                <p className="description">
                  Choose a carrier image to hide the encrypted
                  message inside.
                </p>


                <label className="upload-area">

                  <input
                    type="file"
                    accept="image/png,image/jpeg,image/jpg"
                    onChange={handleImageUpload}
                  />

                  <div className="upload-icon">
                    🖼️
                  </div>

                  <strong>
                    {image
                      ? image.name
                      : "Choose a carrier image"}
                  </strong>

                  <span>
                    PNG or JPG images supported
                  </span>

                </label>


                {imagePreview && (

                  <div className="image-preview">

                    <img
                      src={imagePreview}
                      alt="Selected carrier"
                    />

                  </div>

                )}
                {stegoImage && (

                  <div className="download-section">

                    <div className="success-message">
                      ✓ Message successfully hidden in image
                    </div>

                    <a
                      href={stegoImage}
                      download="hybridsteg.png"
                      className="download-button"
                    >
                      ⬇ Download Stego Image
                    </a>

                  </div>

                )}

              </div>

            </section>


            {/* Encrypt Button */}

            <button
              className="primary-button"
              onClick={handleEncrypt}
            >
              🔐 Encrypt & Hide Message
            </button>


            <div className="pipeline">

              <span>Plain Text</span>

              <b>→</b>

              <span>Hill Cipher</span>

              <b>→</b>

              <span>S-DES</span>

              <b>→</b>

              <span>Steganography</span>

            </div>

          </div>

        )}


        {/* ========================= */}
        {/* DECRYPT TAB */}
        {/* ========================= */}

        {activeTab === "decrypt" && (

          <div className="workflow">

            <div className="intro">

              <h2>Decrypt Your Hidden Message</h2>

              <p>
                Extract the encrypted message from the image and
                reverse the encryption process.
              </p>

            </div>


            {/* Step 1 */}

            <section className="card">

              <div className="step-number">01</div>

              <div className="card-content">

                <h3>Upload Stego Image</h3>

                <p className="description">
                  Upload the image containing the hidden message.
                </p>


                <label className="upload-area">

                  <input
                    type="file"
                    accept="image/png,image/jpeg,image/jpg"
                    onChange={handleDecryptImageUpload}
                  />

                  <div className="upload-icon">
                    🔍
                  </div>

                  <strong>
                    {decryptImage
                      ? decryptImage.name
                      : "Choose stego image"}
                  </strong>

                  <span>
                    Upload the image containing hidden data
                  </span>

                </label>


                {decryptImagePreview && (

                  <div className="image-preview">

                    <img
                      src={decryptImagePreview}
                      alt="Stego image"
                    />

                  </div>

                )}

              </div>

            </section>


            {/* Step 2 */}

            <section className="card">

              <div className="step-number">02</div>

              <div className="card-content">

                <h3>S-DES Decryption</h3>

                <p className="description">
                  Enter the same 10-bit key used during encryption.
                </p>

                <label className="input-label">
                  S-DES Secret Key
                </label>

                <input
                  type="text"
                  className="text-input binary-input"
                  maxLength="10"
                  placeholder="Example: 1010000010"
                  value={decryptSdesKey}
                  onChange={(e) =>
                    setDecryptSdesKey(
                      e.target.value.replace(/[^01]/g, "")
                    )
                  }
                />

              </div>

            </section>


            {/* Step 3 */}

            <section className="card">

              <div className="step-number">03</div>

              <div className="card-content">

                <h3>Hill Cipher Decryption</h3>

                <p className="description">
                  Enter the same matrix used during encryption.
                </p>


                <div className="matrix-selection">

                  <label>Matrix Size</label>

                  <div className="radio-group">

                    <label className="radio-option">

                      <input
                        type="radio"
                        checked={decryptMatrixSize === 2}
                        onChange={() =>
                          changeDecryptMatrixSize(2)
                        }
                      />

                      <span>2 × 2</span>

                    </label>


                    <label className="radio-option">

                      <input
                        type="radio"
                        checked={decryptMatrixSize === 3}
                        onChange={() =>
                          changeDecryptMatrixSize(3)
                        }
                      />

                      <span>3 × 3</span>

                    </label>

                  </div>

                </div>


                <label className="input-label">
                  Decryption Matrix
                </label>

                <div className="matrix">

                  {decryptMatrix.map((row, rowIndex) => (

                    <div
                      className="matrix-row"
                      key={rowIndex}
                    >

                      {row.map((value, colIndex) => (

                        <input
                          key={colIndex}
                          type="number"
                          className="matrix-input"
                          value={value}
                          onChange={(e) =>
                            updateDecryptMatrix(
                              rowIndex,
                              colIndex,
                              e.target.value
                            )
                          }
                        />

                      ))}

                    </div>

                  ))}

                </div>

              </div>

            </section>


            {/* Decrypt Button */}

            <button
              className="primary-button decrypt-button"
              onClick={handleDecrypt}
            >
              🔓 Extract & Decrypt
            </button>


            {/* Result */}

            {decryptedText && (

              <section className="decrypted-result">

                <div className="result-icon">
                  ✓
                </div>

                <div>

                  <h3>Original Plain Text</h3>

                  <div className="plaintext-result">
                    {decryptedText}
                  </div>

                </div>

              </section>

            )}


            <div className="pipeline">

              <span>Stego Image</span>

              <b>→</b>

              <span>S-DES</span>

              <b>→</b>

              <span>Hill Cipher</span>

              <b>→</b>

              <span>Plain Text</span>

            </div>

          </div>

        )}

      </main>


      {/* Footer */}

      <footer>

        <p>
          HybridSteg • Hill Cipher + S-DES + Steganography
        </p>

      </footer>

    </div>
  );
}



export default App;