// src/components/ui/Button.jsx
const Button = ({ children, onClick, type = 'button', variant = 'primary', disabled = false }) => {
  const baseClasses = "px-4 py-2 rounded-md font-semibold focus:outline-none focus:ring-2 focus:ring-offset-2 transition-all duration-300 ease-in-out";
  
  const variants = {
    primary: "bg-primary text-white hover:bg-primary-dark focus:ring-primary-light",
    secondary: "bg-gray-200 text-gray-800 hover:bg-gray-300 focus:ring-gray-400",
    accent: "bg-accent text-white hover:bg-accent-dark focus:ring-accent-light",
  };

  const disabledClasses = "opacity-50 cursor-not-allowed";

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`${baseClasses} ${variants[variant]} ${disabled ? disabledClasses : ''}`}
    >
      {children}
    </button>
  );
};
export default Button;
