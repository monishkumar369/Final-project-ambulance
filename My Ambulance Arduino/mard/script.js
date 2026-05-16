// Function to save login details
function saveLogin() {
  const email = $('#emailInput').val();
  const aadhar = $('#aadharInput').val();
  const password = $('#passwordInput').val();
  const loginDetails = { email, aadhar, password };

  $.ajax({
    url: 'http://127.0.0.1:5000/save_login',
    type: 'POST',
    contentType: 'application/json',
    data: JSON.stringify(loginDetails),
    success: function(response) {
      alert(response.message);
      $('#loginModal').css('display', 'none');
    },
    error: function(xhr, status, error) {
      console.error(xhr.responseText);
    }
  });
}

// Function to save fine details
function saveFine() {
  const email = $('#fineEmailInput').val();
  const fineAmount = $('#fineAmountInput').val();
  const reason = $('#fineReasonInput').val();
  const fineDetails = { email, fine_amount: fineAmount, reason };

  $.ajax({
    url: 'http://127.0.0.1:5000/save_fine',
    type: 'POST',
    contentType: 'application/json',
    data: JSON.stringify(fineDetails),
    success: function(response) {
      alert(response.message);
      $('#fineModal').css('display', 'none');
    },
    error: function(xhr, status, error) {
      console.error(xhr.responseText);
    }
  });
}

// Function to display users
function displayUsers(users) {
  var usersHTML = "<h2>Users List</h2>";
  users.forEach(function(user) {
    usersHTML += "<p>Email: " + user.email + ", Aadhar: " + user.aadhar + "</p>";
  });
  $('#usersContainer').html(usersHTML);
}

// Event listener for login button click
$('#loginBtn').click(function() {
  $('#loginModal').css('display', 'block');
});

// Event listener for fine button click
$('#fineBtn').click(function() {
  $('#fineModal').css('display', 'block');
});

// Event listener for user button click
$('#userBtn').click(function() {
  $.get('http://127.0.0.1:5000/get_users', function(users) {
    displayUsers(users);
  });
});

// Event listener for close button in login modal
$('.close').click(function() {
  $('#loginModal').css('display', 'none');
});

// Event listener for close button in fine modal
$('.close').click(function() {
  $('#fineModal').css('display', 'none');
});

// Event listener for close button in confirmation modal
$('.close-confirm').click(function() {
  $('#confirmationModal').css('display', 'none');
});

// Function to handle emergency button click
const handleEmergency = () => {
  // Show the confirmation modal
  $('#confirmationModal').css('display', 'block');
};

// Function to handle confirming the emergency
const confirmEmergency = () => {
  // Handle confirming the emergency here
  // For demonstration, just close the confirmation modal
  $('#confirmationModal').css('display', 'none');
};

// Add event listener for the emergency button
$('#emergencyBtn').click(handleEmergency);

// Add event listener for the confirm button
$('#confirmBtn').click(confirmEmergency);