// src/components/Stepper.jsx
const Stepper = ({ steps, currentStep }) => {
  return (
    <div className="w-full px-4 sm:px-0">
      <div className="flex justify-between items-center">
        {steps.map((step, index) => (
          <div key={index} className="flex-1 flex items-center">
            <div className="flex flex-col items-center">
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center text-white transition-colors duration-300 ${
                  currentStep > index + 1 ? 'bg-primary' : currentStep === index + 1 ? 'bg-primary-dark' : 'bg-gray-300'
                }`}
              >
                {currentStep > index + 1 ? '✓' : index + 1}
              </div>
              <p className={`text-xs mt-1 text-center ${currentStep >= index + 1 ? 'text-gray-800 font-semibold' : 'text-gray-500'}`}>
                {step}
              </p>
            </div>
            {index < steps.length - 1 && (
              <div className={`flex-1 h-1 mx-2 transition-colors duration-300 ${currentStep > index + 1 ? 'bg-primary' : 'bg-gray-300'}`}></div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
export default Stepper;
