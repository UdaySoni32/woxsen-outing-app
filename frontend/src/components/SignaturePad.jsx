// src/components/SignaturePad.jsx
import React, { useRef } from 'react';
import SignaturePad from 'react-signature-pad-wrapper';
import './SignaturePad.css';

const SignaturePadComponent = ({ handleSave }) => {
  const sigPadRef = useRef(null);

  const clearPad = () => {
    sigPadRef.current.clear();
  };

  const saveSignature = () => {
    if (sigPadRef.current.isEmpty()) {
      alert("Please provide a signature first.");
      return;
    }
    const signatureBase64 = sigPadRef.current.toDataURL('image/png');
    handleSave(signatureBase64);
  };

  return (
    <div>
      <p>Please sign below:</p>
      <div className="sigContainer">
        <SignaturePad
          ref={sigPadRef}
          options={{ penColor: 'black' }}
          canvasProps={{ className: 'sigPad' }}
        />
      </div>
      <div>
        <button onClick={clearPad}>Clear</button>
        <button onClick={saveSignature}>Save Signature</button>
      </div>
    </div>
  );
};

export default SignaturePadComponent;


