// src/components/steps/SignaturePad.jsx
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
      <div className="sigContainer">
        <SignaturePad
          ref={sigPadRef}
          options={{ penColor: 'black' }}
          canvasProps={{ className: 'sigPad' }}
        />
      </div>
      <div className="mt-2 flex space-x-2">
        <button type="button" onClick={clearPad} className="text-sm text-gray-600 hover:underline">Clear</button>
        <button type="button" onClick={saveSignature} className="text-sm text-blue-600 hover:underline font-semibold">Save Signature</button>
      </div>
    </div>
  );
};

export default SignaturePadComponent;
