import "vuetify/styles";
import { createVuetify } from "vuetify";
import { VApp, VDialog, VProgressCircular } from "vuetify/components";

const darkTheme = {
  dark: true,
  colors: {
    background: "#141516",
    surface: "#202224",
    primary: "#ff644b",
    secondary: "#a9bfd5",
    success: "#a1c8b3",
    error: "#ff644b",
  },
};

const lightTheme = {
  dark: false,
  colors: {
    background: "#f7f6f1",
    surface: "#e9e9e3",
    primary: "#b8301a",
    secondary: "#415e78",
    success: "#37644f",
    error: "#b8301a",
  },
};

export const vuetify = createVuetify({
  components: {
    VApp,
    VDialog,
    VProgressCircular,
  },
  theme: {
    defaultTheme: "dark",
    themes: {
      dark: darkTheme,
      light: lightTheme,
    },
  },
  defaults: {
    global: {
      rounded: 0,
      elevation: 0,
      ripple: false,
    },
  },
});
