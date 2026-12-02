const packet = [68, 64, 87, 69, 17, 21, 88, 64, 23, 86, 68, 75, 87, 124, 18, 77, 124, 87, 75, 16, 124, 65, 81, 16, 23, 72, 83, 19, 18, 77, 87, 94];

function rebuild(data) {
    return data.map(value => String.fromCharCode(value ^ 0x23)).join("");
}

function validateSession() {
    let sessionValue = rebuild(packet);

    if (sessionValue.length > 0) {
        console.log("Session validation complete.");
    }

    sessionValue = "[cleared]";

    return "Access denied.";
}

console.log(validateSession());
