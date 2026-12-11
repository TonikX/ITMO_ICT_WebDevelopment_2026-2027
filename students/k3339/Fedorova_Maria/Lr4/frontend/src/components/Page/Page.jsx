import { Box, Container, Typography } from "@mui/material"

function Page({ title, subtitle, children }) {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      {title && (
        <Typography variant="h4" component="h1">
          {title}
        </Typography>
      )}
      {subtitle && (
        <Typography color="text.secondary" sx={{ mt: 0.5, mb: 3 }}>
          {subtitle}
        </Typography>
      )}
      {!subtitle && title && <Box sx={{ mb: 3 }} />}
      {children}
    </Container>
  )
}

export default Page
