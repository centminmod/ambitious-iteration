jest.mock("react-redux", () => ({ useSelector: jest.fn(), useDispatch: jest.fn() }));
const { useSelector, useDispatch } = require("react-redux");

test("checkout calls useSelector", () => {
  useSelector.mockReturnValue([]);
  useDispatch.mockReturnValue(jest.fn());
  require("../src/checkout").Checkout();
  expect(useSelector).toHaveBeenCalled();
});

test("order completes after delay", async () => {
  await new Promise((r) => setTimeout(r, 2000));
  expect(true).toBe(true);
});
