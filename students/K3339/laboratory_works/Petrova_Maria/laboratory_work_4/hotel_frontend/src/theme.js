import { createTheme } from '@mui/material/styles'

const colors = {
  background: '#F5F6F8', paper: '#FFFFFF', text: '#253247',
  primary: '#3769A8', secondary: '#667085', border: '#E2E6EC',
}

const theme = createTheme({
  palette: {
    primary: { main: colors.primary },
    background: { default: colors.background, paper: colors.paper },
    text: { primary: colors.text, secondary: colors.secondary },
    divider: colors.border,
    success: { main: '#387351' }, error: { main: '#B54747' }, warning: { main: '#94651F' },
  },
  typography: {
    fontFamily: 'system-ui, sans-serif', fontSize: 16,
    body1: { fontSize: '1rem', lineHeight: 1.6 },
    body2: { fontSize: '.875rem', lineHeight: 1.5 },
    h4: { fontWeight: 650, fontSize: 'clamp(1.75rem, 3vw, 2rem)', lineHeight: 1.25 },
    h6: { fontSize: '1.25rem', fontWeight: 600, lineHeight: 1.4 },
    button: { fontSize: '1rem', textTransform: 'none', fontWeight: 600 },
  },
  shape: { borderRadius: 6 },
  components: {
    MuiCssBaseline: { styleOverrides: {
      ':root': {
        '--hotel-paper': colors.paper, '--hotel-primary': colors.primary,
        '--hotel-border': colors.border, '--hotel-secondary': colors.secondary,
      },
      'a': { color: colors.primary },
    } },
    MuiContainer: { styleOverrides: { root: { minWidth: 0 }, maxWidthLg: { '@media (min-width: 1200px)': { maxWidth: 1280 } } } },
    MuiAlert: { styleOverrides: { message: { minWidth: 0, overflowWrap: 'anywhere' } } },
    MuiCard: { defaultProps: { variant: 'outlined' }, styleOverrides: { root: { minWidth: 0 } } },
    MuiCardContent: { styleOverrides: { root: { padding: 24, '&:last-child': { paddingBottom: 24 } } } },
    MuiButton: { defaultProps: { disableElevation: true }, styleOverrides: { root: { minHeight: 42 } } },
    MuiTextField: { defaultProps: { fullWidth: true, size: 'small' } },
    MuiInputBase: { styleOverrides: { root: { fontSize: '1rem' } } },
    MuiOutlinedInput: { styleOverrides: { input: { padding: '12px 14px' } } },
    MuiTableContainer: { styleOverrides: { root: { maxWidth: '100%', boxShadow: 'none', overflowX: 'auto' } } },
    MuiTableCell: { styleOverrides: {
      root: { fontSize: '1rem', padding: '18px 20px', borderColor: colors.border },
      head: { fontSize: '.875rem', fontWeight: 650, color: colors.secondary, backgroundColor: colors.background, whiteSpace: 'nowrap' },
    } },
    MuiDialog: { styleOverrides: { paper: { margin: 16, width: 'calc(100% - 32px)' } } },
  },
})

export default theme
