// src/components/steps/PreviewAndPay.jsx
import Button from '../ui/Button';

const PreviewAndPay = ({ formData, prevStep }) => {
  
  const handlePayAndDownload = () => {
    // This is a mock function for the UI.
    // In a real integration, this would trigger the payment flow,
    // and on success, trigger the PDF generation and download.
    alert("Proceeding to payment... (UI Mock)");
  };

  return (
    <div>
      <h2 className="text-xl font-semibold text-gray-800 border-b pb-2 mb-6">Step 4: Preview & Pay</h2>
      
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
        
        {/* Left Column: Preview */}
        <div className="lg:col-span-3 border rounded-lg p-6 bg-gray-50 shadow-inner">
          <h3 className="font-bold text-center text-xl text-primary">Woxsen University</h3>
          <h4 className="text-center text-lg text-primary-dark mb-4">Outing Consent Form (Preview)</h4>
          
          <div className="text-base text-gray-700 space-y-4">
            <div className="grid grid-cols-2 gap-2">
              <p className="font-semibold text-primary">Student Name:</p>
              <p>{formData.studentName}</p>
              <p className="font-semibold text-primary">Student ID:</p>
              <p>{formData.studentId}</p>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <p className="font-semibold text-primary">Program:</p>
              <p>{formData.program}</p>
              <p className="font-semibold text-primary">Batch / Section:</p>
              <p>{formData.batchSection}</p>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <p className="font-semibold text-primary">Student Email:</p>
              <p>{formData.studentEmail}</p>
              <p className="font-semibold text-primary">Student Mobile:</p>
              <p>{formData.studentMobile}</p>
            </div>
            
            <hr className="my-4 border-gray-200" />

            <div className="grid grid-cols-2 gap-2">
              <p className="font-semibold text-primary">Purpose:</p>
              <p className="col-span-2">{formData.outingPurpose}</p>
              <p className="font-semibold text-primary">Leaving:</p>
              <p>{new Date(formData.leavingTime).toLocaleString()}</p>
              <p className="font-semibold text-primary">Return:</p>
              <p>{new Date(formData.returnTime).toLocaleString()}</p>
            </div>
            
            <hr className="my-4 border-gray-200" />

            <div className="grid grid-cols-2 gap-2">
              <p className="font-semibold text-primary">Father's Name:</p>
              <p>{formData.fatherName}</p>
              <p className="font-semibold text-primary">Father's Email:</p>
              <p>{formData.fatherEmail}</p>
              <p className="font-semibold text-primary">Father's Mobile:</p>
              <p>{formData.fatherMobile}</p>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <p className="font-semibold text-primary">Mother's Name:</p>
              <p>{formData.motherName}</p>
              <p className="font-semibold text-primary">Mother's Email:</p>
              <p>{formData.motherEmail}</p>
              <p className="font-semibold text-primary">Mother's Mobile:</p>
              <p>{formData.motherMobile}</p>
            </div>

            {formData.parentSignature && (
              <div className="mt-4">
                <p className="font-semibold text-primary">Parent/Guardian Signature:</p>
                <img src={formData.parentSignature} alt="Signature" className="mt-2 border border-gray-300 rounded" style={{maxWidth: '180px'}} />
              </div>
            )}
            
            <hr className="my-4 border-gray-200" />

            <div className="text-sm italic text-gray-600 mt-6">
              <p>I, {formData.studentName}, am fully aware of the outing details mentioned above. I take full responsibility for my actions and well-being during this period. I will adhere to all university regulations and local laws.</p>
              <p className="mt-2">This consent is valid for the specified outing period only.</p>
            </div>
          </div>
        </div>

        {/* Right Column: Payment */}
        <div className="lg:col-span-2">
          <div className="border border-gray-300 rounded-lg p-6 shadow-md bg-white sticky top-8">
            <h3 className="text-lg font-bold text-primary mb-4">Confirm & Pay</h3>
            <div className="flex justify-between items-baseline my-4 pb-4 border-b border-gray-200">
              <span className="text-gray-700">Form Generation Fee</span>
              <span className="font-bold text-3xl text-accent">₹10</span>
            </div>
            <p className="text-sm text-gray-600 mb-4">Select a payment method (UI Mock):</p>
            <div className="space-y-3">
              <button className="w-full text-left p-3 border border-gray-300 rounded-md bg-gray-50 hover:bg-gray-100 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-accent focus:border-transparent">
                <span className="font-semibold text-gray-800">GPay</span>
              </button>
              <button className="w-full text-left p-3 border border-gray-300 rounded-md bg-gray-50 hover:bg-gray-100 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-accent focus:border-transparent">
                <span className="font-semibold text-gray-800">PhonePe</span>
              </button>
              <button className="w-full text-left p-3 border border-gray-300 rounded-md bg-gray-50 hover:bg-gray-100 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-accent focus:border-transparent">
                <span className="font-semibold text-gray-800">Paytm</span>
              </button>
            </div>
            <div className="mt-8">
              <Button onClick={handlePayAndDownload} type="button" variant="accent" className="w-full py-3">
                Pay & Download PDF (Mock)
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="flex justify-between pt-8 mt-8 border-t border-gray-200">
        <Button type="button" variant="secondary" onClick={prevStep}>
          Previous
        </Button>
      </div>
    </div>
  );
};

export default PreviewAndPay;

